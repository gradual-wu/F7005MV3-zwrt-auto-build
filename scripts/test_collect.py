"""Exercise both upstream naming conventions and reject incorrect images."""

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from collect import collect


class CollectionTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src = Path(tmp.name)
        self.out = self.src / "out"

    def fixture(self, profile, prefix):
        images = []
        for suffix in ("initramfs.itb", "squashfs-sysupgrade.bin"):
            name = f"{prefix}-{suffix}"
            data = name.encode()
            (self.src / name).write_bytes(data)
            images.append(dict(name=name, size=len(data), sha256=hashlib.sha256(data).hexdigest()))
        device = dict(image_prefix=prefix, supported_devices=[profile.replace("_", ",")], images=images)
        manifest = dict(target="zte/zx279133", profiles={profile: device})
        (self.src / "profiles.json").write_text(json.dumps(manifest), encoding="utf-8")
        return images

    def test_both_devices_share_build_target_only(self):
        for profile, prefix in (("zte_f7005mv3", "zwrt-zte-zx279133-zte_f7005mv3"),
                                ("zte_g7615", "zwrt-zte-zx279132-zte_g7615")):
            images = self.fixture(profile, prefix)
            collect(profile, self.src, self.out)
            lines = (self.out / f"{profile}.sha256").read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines, [f"{i['sha256']}  {i['name']}" for i in images])
            for image in images:
                self.assertEqual((self.out / image["name"]).read_bytes(), image["name"].encode())

    def test_wrong_soc(self):
        self.fixture("zte_g7615", "zwrt-zte-zx279133-zte_g7615")
        with self.assertRaisesRegex(ValueError, "zx279132"):
            collect("zte_g7615", self.src, self.out)

    def test_corruption_does_not_export_partial_pair(self):
        second = self.fixture("zte_g7615", "zwrt-zte-zx279132-zte_g7615")[1]
        (self.src / second["name"]).write_bytes(b"x" * second["size"])
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            collect("zte_g7615", self.src, self.out)
        self.assertFalse(self.out.exists())
