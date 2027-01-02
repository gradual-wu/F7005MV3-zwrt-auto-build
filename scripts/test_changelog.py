"""Check release selection, comparison and rendering without network access."""

import json
import subprocess
import unittest
from unittest.mock import patch

from changelog import UPSTREAM, complete, compare, entry, notes, published


BASE = "a" * 40
HEAD = "b" * 40
REPO = "owner/builder"
TAG = "zwrt-2026-12-24-aaaaaaaa-4"


def item(message, sha=HEAD):
    return {"sha": sha, "commit": {"message": message}}


class ChangeTests(unittest.TestCase):
    @patch("changelog.subprocess.check_output")
    def test_latest_published_header_only(self, gh):
        header = f"[ZWRT next · {BASE}](https://github.com/{UPSTREAM}/commit/{BASE})"
        gh.return_value = "\n".join(json.dumps(row + [[]]) for row in [
            ["2026-12-25", TAG, header],
            ["2026-12-24", TAG[:-1] + "3", f"Other link (https://github.com/{UPSTREAM}/commit/{HEAD})"],
            ["2026-12-26", "zwrt-staging", header]])
        self.assertEqual(published(REPO), [("2026-12-25", TAG, BASE, False), ("2026-12-24", TAG[:-1] + "3", None, False)])

    @patch("changelog.subprocess.check_output")
    def test_master_release_requires_matching_sha(self, gh):
        header = f"[ZWRT master · {BASE}](https://github.com/{UPSTREAM}/commit/{BASE})"
        gh.return_value = json.dumps(["2027-01-02", TAG, header, []])
        self.assertEqual(published(REPO)[0][2], BASE)
        gh.return_value = gh.return_value.replace(f"/commit/{BASE}", f"/commit/{HEAD}")
        self.assertIsNone(published(REPO)[0][2])

    def test_referencing_fixes_is_not_itself_a_repair(self):
        self.assertFalse(entry(REPO, item("List upstream fixes and build changes"))[0])
        self.assertTrue(entry(UPSTREAM, item("zte: fixes incorrect device name"))[0])

    @patch("changelog.subprocess.check_output")
    def test_rebuild_and_first_release(self, gh):
        self.assertIn("首次发布", notes([], HEAD, REPO, HEAD))
        self.assertIn("没有新增提交", compare(UPSTREAM, HEAD, HEAD, "ZWRT", 80))
        gh.assert_not_called()

    @patch("changelog.subprocess.check_output")
    def test_upstream_and_builder_have_separate_bases(self, gh):
        gh.return_value = json.dumps(dict(total_commits=4, behind_by=0, commits=[
            item("feat: new page"), item("zte: fix wifi"), item("修复界面"),
            item("restore link\n\nFixes: 1111111")]))
        result = notes([("2026-12-24", TAG, BASE, False)], HEAD, REPO, HEAD)
        self.assertIn(f"{UPSTREAM}/compare/{BASE}...{HEAD}", result)
        self.assertIn(f"{REPO}/compare/{TAG}...{HEAD}", result)
        self.assertIn(f"{UPSTREAM}/commit/{HEAD}", result)
        self.assertIn("新增 4 条提交", result)
        for title in ["fix wifi", "修复界面", "restore link"]:
            self.assertLess(result.index(title), result.index("其他提交"))

    @patch("changelog.subprocess.check_output")
    def test_untrusted_title_divergence_and_limit(self, gh):
        gh.return_value = json.dumps(dict(total_commits=3, behind_by=1, commits=[
            item("a` [link](url) @user\n\n# body"), item("hidden")]))
        result = compare(UPSTREAM, BASE, HEAD, "ZWRT", 1)
        self.assertIn("前 1 条", result)
        self.assertIn("分叉或回退", result)
        self.assertNotIn("hidden", result)
        self.assertNotIn("# body", result)
        self.assertIn("`aˋ [link](url) @user`", result)

    @patch("changelog.subprocess.check_output", side_effect=subprocess.CalledProcessError(1, "gh"))
    def test_unavailable_compare_keeps_link(self, gh):
        with patch("builtins.print"):
            result = compare(UPSTREAM, BASE, HEAD, "ZWRT", 80)
        self.assertIn("暂时无法", result)
        self.assertIn(f"/compare/{BASE}...{HEAD}", result)

    def test_skip_only_complete_releases(self):
        assets = ["SHA256SUMS-261224-aaaaaaaa.txt"]
        for model in ("zx279133-zte_f7005mv3", "zx279132-zte_g7615", "zx279132-zte_g7615-travel"):
            for suffix in ("initramfs.itb", "squashfs-sysupgrade.bin"):
                assets.append(f"zwrt-zte-{model}-261224-aaaaaaaa-{suffix}")
        self.assertTrue(complete(TAG, BASE, assets))
        self.assertFalse(complete(TAG, HEAD, assets))
        for file in assets:
            self.assertFalse(complete(TAG, BASE, set(assets) - {file}))
