"""Exercise feed pairing and reject mismatched or unsafe artifacts."""

import hashlib
from io import BytesIO
from pathlib import Path
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory
import unittest

from pages import batches, unpack


class FeedTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.names = ["kmods-zte_f7005mv3-123-1.tar.zst", "kmods-zte_g7615-123-2.tar.zst"]

    def releases(self, names):
        return [dict(tag_name="zwrt-2026-12-24-abcdef12-4", draft=False, prerelease=False,
                     assets=[{"name": n} for n in names])]

    def test_retry_and_legacy_release(self):
        self.assertEqual(list(batches(self.releases(["firmware.bin"]))), [])
        self.assertEqual(list(batches(self.releases(self.names)))[0][1], self.names)

    def test_reject_missing_device_and_mixed_runs(self):
        for names in (self.names[:1], [self.names[0], self.names[1].replace("123", "124")]):
            with self.assertRaises(ValueError):
                list(batches(self.releases(names)))

    def test_wrong_checksum(self):
        archive = self.dir / self.names[0]
        archive.write_bytes(b"bad")
        with self.assertRaisesRegex(ValueError, "checksum"):
            unpack(archive, "0" * 64, self.dir / "site")

    @unittest.skipUnless(shutil.which("zstd"), "needs zstd")
    def test_feed_files_only(self):
        for i, name in enumerate(("packages/kmod-tun-1.apk", "packages/../index.html", "packages/key.pem")):
            raw = self.dir / f"{i}.tar"
            with tarfile.open(raw, "w") as tar:
                for entry in ("packages/packages.adb", name):
                    info = tarfile.TarInfo(entry)
                    info.size = 1
                    tar.addfile(info, BytesIO(b"x"))
            subprocess.run(["zstd", "-q", str(raw)], check=True)
            archive = raw.with_suffix(".tar.zst")
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            dest = self.dir / str(i)
            if i == 0:
                unpack(archive, digest, dest)
                self.assertEqual((dest / "packages.adb").read_bytes(), b"x")
            else:
                with self.assertRaisesRegex(ValueError, "Unexpected"):
                    unpack(archive, digest, dest)
