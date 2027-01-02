"""Generate firmware release notes from the last published build, not from its date."""

import json
import os
from pathlib import Path
import re
import subprocess

from collect import VARIANTS, filenames

UPSTREAM = "fxfall/ZWRT"
REVISION = re.compile(r"^\[ZWRT (?:master|next) · ([0-9a-f]{40})\]\(https://github\.com/fxfall/ZWRT/commit/\1\)")
TAG = re.compile(r"zwrt-\d{4}-\d{2}-\d{2}-[0-9a-f]{8}-\d+")
FIX = re.compile(
    r"\b(?:fix|fixed|bugfix|hotfix|correct|resolve[sd]?|repair|revert)\b"
    r"|(?:^|:\s*)fixes\b|修复|修正|纠正|回退", re.I)


def complete(tag, sha, assets):
    _, year, month, day, revision, _ = tag.split("-")
    if not sha or revision != sha[:8]:
        return False
    build = f"{year[-2:]}{month}{day}-{revision}"
    needed = {name for variant in VARIANTS for name in filenames(variant, build)}
    needed.add(f"SHA256SUMS-{build}.txt")
    return needed.issubset(assets)


def published(repo):
    # Only the first line identifies the firmware. Other commit links are changelog entries.
    query = ('.[] | select(.draft == false and .prerelease == false and (.tag_name | startswith("zwrt-")))'
             ' | [.published_at, .tag_name, ((.body // "") | split("\\n")[0]), [.assets[] | select(.state == "uploaded" and .size > 0) | .name]] | @json')
    data = subprocess.check_output(["gh", "api", "--paginate", f"repos/{repo}/releases?per_page=100",
                                    "--jq", query], text=True)
    releases = []
    for line in data.splitlines():
        date, tag, header, assets = json.loads(line)
        if date and TAG.fullmatch(tag):
            match = REVISION.match(header)
            sha = match[1] if match else None
            releases.append((date, tag, sha, complete(tag, sha, assets)))
    return sorted(releases, reverse=True)


def entry(repo, item):
    sha = item["sha"]
    if not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("Invalid commit SHA")
    message = item["commit"]["message"]
    title = message.partition("\n")[0].strip() or "无标题"
    fix = bool(FIX.search(title) or re.search(r"(?im)^fixes\s*:", message))
    # Keep arbitrary upstream Markdown, mentions and HTML inside a single code span.
    subject = " ".join(title.split()).replace("`", "ˋ")
    if len(subject) > 180:
        subject = subject[:179] + "…"
    return fix, f"- [`{sha[:8]}`](https://github.com/{repo}/commit/{sha}) `{subject}`"


def compare(repo, base, head, label, limit):
    url = f"https://github.com/{repo}/compare/{base}...{head}"
    heading = f"### {label} · [完整对比]({url})"
    if base == head:
        return f"### {label}\n\n与上次发布使用相同的提交，没有新增提交。"
    try:
        result = json.loads(subprocess.check_output(
            ["gh", "api", f"repos/{repo}/compare/{base}...{head}?per_page=100"], text=True))
        total = result["total_commits"]
        behind = result["behind_by"]
        items = [entry(repo, item) for item in result["commits"][:limit]]
        if total and not items:
            raise ValueError("Empty comparison")
    except (subprocess.CalledProcessError, ValueError, KeyError, TypeError):
        print(f"::warning::Could not load comparison for {repo}. See {url}")
        return f"{heading}\n\n暂时无法读取提交列表，请查看完整对比。"

    print(f"{repo}: {base}...{head}, {total} new commits, {sum(fix for fix, _ in items)} marked fixes/reverts shown")
    lines = [heading, ""]
    if behind:
        lines.append(f"提交历史发生分叉或回退。上版有 {behind} 条提交不在本版历史中。")
    if not total:
        return "\n".join(lines + ["没有新增提交。"])
    summary = f"新增 {total} 条提交。"
    if total > len(items):
        summary += f"以下列出前 {len(items)} 条，其余见完整对比。"
    lines.append(summary)
    for flag, group in ((True, "修复与回退"), (False, "其他提交")):
        rows = [line for fix, line in items if fix == flag]
        if rows:
            lines.extend(["", f"**{group}**", "", *rows])
    return "\n".join(lines)


def notes(releases, source, repo, builder):
    if not releases:
        return "## 本次更新\n\n首次发布，暂无上一版可供对比。"
    _, tag, base, _ = releases[0]
    previous = f"[{tag}](https://github.com/{repo}/releases/tag/{tag})"
    upstream = (compare(UPSTREAM, base, source, "ZWRT 上游", 80) if base else
                "### ZWRT 上游\n\n上次发布缺少可识别的上游提交号，无法自动对比。")
    workflow = compare(repo, tag, builder, "本仓库构建与配置", 20)
    return (f"## 本次更新\n\n上次发布为 {previous}。修复与回退按提交标题和 Fixes 标记自动归类。"
            f"\n\n{upstream}\n\n{workflow}")


def main():
    source = os.environ["SOURCE_SHA"]
    repo = os.environ["GITHUB_REPOSITORY"]
    try:
        releases = published(repo)
    except (subprocess.CalledProcessError, ValueError):
        if os.environ["GITHUB_EVENT_NAME"] != "workflow_dispatch":
            raise  # A failed lookup must never cause a duplicate scheduled build.
        print("::warning::Release history unavailable for manual build")
        releases = None
    seen = any(sha == source and full for _, _, sha, full in releases or [])
    print(f"Published revision: {seen}, previous tag: {releases[0][1] if releases else 'none'}")
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print(f"published={str(seen).lower()}", file=out)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
        print(f"Already released: {str(seen).lower()}", file=summary)
        if seen and os.environ["GITHUB_EVENT_NAME"] == "schedule":
            return
        text = (notes(releases, source, repo, os.environ["GITHUB_SHA"]) if releases is not None else
                "## 本次更新\n\n暂时无法读取上次发布记录，请查看构建日志。")
        print("\n" + text, file=summary)
        Path("changes.md").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
