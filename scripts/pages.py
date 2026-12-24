"""Rebuild a bounded Pages site from the newest signed ZWRT package archives."""

import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory


ARCHIVE = re.compile(r"kmods-(zte_f7005mv3|zte_g7615)-(\d+)-\d+\.tar\.zst")
LIMIT = 850 * 1024 * 1024


def batches(releases):
    for release in releases:
        tag = release["tag_name"]
        if release["draft"] or release["prerelease"] or not re.fullmatch(r"zwrt-[0-9a-f-]+", tag):
            continue
        names = [a["name"] for a in release["assets"] if ARCHIVE.fullmatch(a["name"])]
        if not names:  # Older firmware releases have no feeds.
            continue
        matches = [ARCHIVE.fullmatch(n) for n in names]
        if len(names) != 2 or len({m[1] for m in matches}) != 2 or matches[0][2] != matches[1][2]:
            raise ValueError(f"Incomplete or mixed firmware batch: {tag}")
        yield tag, sorted(names)


def unpack(archive, digest, dest):
    with archive.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Bad checksum for {archive.name}")
    dest.mkdir()
    with TemporaryDirectory() as tmp:
        raw = Path(tmp) / "feed.tar"
        subprocess.run(["zstd", "-dq", str(archive), "-o", str(raw)], check=True)
        with tarfile.open(raw) as tar:
            for member in tar:
                if not member.isfile() or not re.fullmatch(
                    r"packages/(packages\.adb|[a-zA-Z0-9_+.~@-]+\.apk)", member.name
                ):
                    raise ValueError(f"Unexpected feed entry: {member.name}")
                with tar.extractfile(member) as src, (dest / Path(member.name).name).open("xb") as out:
                    shutil.copyfileobj(src, out)
    if not (dest / "packages.adb").stat().st_size or not any(dest.glob("kmod-*.apk")):
        raise ValueError(f"Missing index or modules: {archive.name}")


def main():
    releases = json.loads(subprocess.check_output(["gh", "api", "repos/{owner}/{repo}/releases?per_page=30"]))
    site = Path("site")
    site.mkdir()
    links = []
    total = 0
    for tag, names in batches(releases):
        with TemporaryDirectory(dir=".") as tmp:
            folder = Path(tmp)
            args = ["gh", "release", "download", tag, "--dir", tmp, "--pattern", "SHA256SUMS.txt"]
            for name in names:
                args.extend(["--pattern", name])
            subprocess.run(args, check=True)
            sums = {name: digest for digest, name in (line.split() for line in
                    (folder / "SHA256SUMS.txt").read_text().splitlines())}
            feeds = []
            for name in names:
                dest = folder / name.removesuffix(".tar.zst")
                unpack(folder / name, sums[name], dest)
                feeds.append(dest)
                total += sum(f.stat().st_size for f in dest.iterdir())
            if total > LIMIT:
                break
            for dest in feeds:
                dest.rename(site / dest.name)
                links.append(f'<li>{tag} · <a href="{dest.name}/packages.adb">{dest.name}</a></li>')
        if len(links) >= 6:
            break
    if not links:
        raise ValueError("No complete feeds fit in Pages")
    (site / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>ZWRT kmods</title>'
        '<h1>ZWRT kmods</h1><p>请使用固件随附的地址，勿混用机型或构建批次。</p><ul>'
        + "\n".join(links) + "</ul>", encoding="utf-8")
    print("\n".join(links))


if __name__ == "__main__":
    main()
