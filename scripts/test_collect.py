"""Exercise both upstream naming conventions and reject incorrect images."""

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from collect import collect, filenames

BUILD = "261228-c5764c3e"


class CollectionTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src = Path(tmp.name)
        self.out = self.src / "out"

    def fixture(self, profile, prefix, target=None):
        images = []
        for suffix in ("initramfs.itb", "squashfs-sysupgrade.bin"):
            name = f"{prefix}-{suffix}"
            data = name.encode()
            (self.src / name).write_bytes(data)
            images.append(dict(name=name, size=len(data), sha256=hashlib.sha256(data).hexdigest()))
        device = dict(image_prefix=prefix, supported_devices=[profile.replace("_", ",")], images=images)
        target = target or ("zte/zx279133" if profile == "zte_f7005mv3" else "zte/zx279132")
        manifest = dict(target=target, profiles={profile: device})
        (self.src / "profiles.json").write_text(json.dumps(manifest), encoding="utf-8")
        return images

    def test_device_specific_targets(self):
        for profile, prefix in (("zte_f7005mv3", "zwrt-zte-zx279133-zte_f7005mv3"),
                                ("zte_g7615", "zwrt-zte-zx279132-zte_g7615")):
            images = self.fixture(profile, prefix)
            collect(profile, self.src, self.out, BUILD)
            lines = (self.out / f"{profile}-{BUILD}.sha256").read_text(encoding="utf-8").splitlines()
            names = [f"{prefix}-{BUILD}-initramfs.itb", f"{prefix}-{BUILD}-squashfs-sysupgrade.bin"]
            self.assertEqual(lines, [f"{i['sha256']}  {name}" for i, name in zip(images, names)])
            for image, name in zip(images, names):
                self.assertEqual((self.out / name).read_bytes(), image["name"].encode())

    def test_legacy_shared_target_rejected(self):
        self.fixture("zte_g7615", "zwrt-zte-zx279132-zte_g7615", target="zte/zx279133")
        with self.assertRaisesRegex(ValueError, "metadata"):
            collect("zte_g7615-travel", self.src, self.out, BUILD)

    def test_wrong_soc(self):
        self.fixture("zte_g7615", "zwrt-zte-zx279133-zte_g7615")
        with self.assertRaisesRegex(ValueError, "zx279132"):
            collect("zte_g7615", self.src, self.out, BUILD)

    def test_corruption_does_not_export_partial_pair(self):
        second = self.fixture("zte_g7615", "zwrt-zte-zx279132-zte_g7615")[1]
        (self.src / second["name"]).write_bytes(b"x" * second["size"])
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            collect("zte_g7615", self.src, self.out, BUILD)
        self.assertFalse(self.out.exists())

    def test_travel_does_not_overwrite_standard(self):
        prefix = "zwrt-zte-zx279132-zte_g7615"
        self.fixture("zte_g7615", prefix)
        for variant in ("zte_g7615", "zte_g7615-travel"):
            collect(variant, self.src, self.out, BUILD)
            for dest in filenames(variant, BUILD):
                self.assertTrue((self.out / dest).is_file())
        self.assertEqual(len(list(self.out.iterdir())), 6)
        self.assertTrue((self.out / f"{prefix}-travel-{BUILD}-initramfs.itb").is_file())

    def test_bad_build_id(self):
        for text in ["261228-next", "20261228-c5764c3e", "../bad", "261228-12345678x"]:
            with self.assertRaises(ValueError):
                filenames("zte_g7615", text)
