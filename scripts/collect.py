"""Check the upstream image manifest before exporting a device's two images."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil


# Both profiles use the zx279133 build directory. G7615 uses its own SoC in filenames.
SOC = {"zte_f7005mv3": "zx279133", "zte_g7615": "zx279132"}


def collect(profile: str, source: Path, output: Path) -> None:
    manifest = json.loads((source / "profiles.json").read_text(encoding="utf-8"))
    device = manifest["profiles"][profile]
    if manifest["target"] != "zte/zx279133" or profile.replace("_", ",", 1) not in device["supported_devices"]:
        raise ValueError(f"Unexpected device metadata for {profile}")

    prefix = f"zwrt-zte-{SOC[profile]}-{profile}"
    if device["image_prefix"] != prefix:
        raise ValueError(f"Expected {prefix}, got {device['image_prefix']!r}")
    images = {img["name"]: img for img in device["images"]}
    verified = []
    for suffix in ("initramfs.itb", "squashfs-sysupgrade.bin"):
        name = f"{prefix}-{suffix}"
        if name not in images:
            raise ValueError(f"Missing {name} in profiles.json, found {sorted(images)}")
        image = source / name
        meta = images[name]
        if image.is_symlink() or not image.is_file() or image.stat().st_size != meta["size"] or not meta["size"]:
            raise ValueError(f"Invalid firmware file or size: {name}")
        digest = hashlib.sha256(image.read_bytes()).hexdigest()
        if digest != meta["sha256"]:
            raise ValueError(f"SHA-256 mismatch: {name}")
        verified.append((digest, name))

    output.mkdir(parents=True, exist_ok=True)
    with (output / f"{profile}.sha256").open("w", encoding="utf-8", newline="\n") as sums:
        for digest, name in verified:
            shutil.copyfile(source / name, output / name)
            print(f"{digest}  {name}", file=sums)
            print(f"{digest}  {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=SOC)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    collect(args.profile, args.source, args.output)
