"""Check the upstream image manifest before exporting a device's two images."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil


def collect(profile: str, source: Path, output: Path) -> None:
    manifest = json.loads((source / "profiles.json").read_text(encoding="utf-8"))
    device = manifest["profiles"][profile]
    if manifest["target"] != "zte/zx279133" or profile.replace("_", ",", 1) not in device["supported_devices"]:
        raise ValueError(f"Unexpected device metadata for {profile}")

    prefix = f"zwrt-zte-zx279133-{profile}"
    images = {img["name"]: img for img in device["images"]}
    output.mkdir(parents=True, exist_ok=True)
    for suffix in ("initramfs.itb", "squashfs-sysupgrade.bin"):
        name = f"{prefix}-{suffix}"
        image = source / name
        meta = images[name]
        if image.is_symlink() or not image.is_file() or image.stat().st_size != meta["size"] or not meta["size"]:
            raise ValueError(f"Invalid firmware file or size: {name}")
        digest = hashlib.sha256(image.read_bytes()).hexdigest()
        if digest != meta["sha256"]:
            raise ValueError(f"SHA-256 mismatch: {name}")
        shutil.copyfile(image, output / name)
        print(f"{digest}  {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("zte_f7005mv3", "zte_g7615"))
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    collect(args.profile, args.source, args.output)
