# Android-Ultimate-MultiBoot
# Copyright 2026 Xiaomi15-MultiOS Contributors
#
# Original project:
# https://github.com/Blue-ISE/Android-Ultimate-MultiBoot
# Based on: https://github.com/Blue-ISE/Xiaomi15-MultiOS
#
# SPDX-License-Identifier: Apache-2.0

"""Inspect repository profiles and ordered kernel inputs, without accessing a phone."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from .validation import unique_object

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"[a-z][a-z0-9_-]*/[a-z][a-z0-9_-]*")
FIELDS = {"schema", "device", "model", "soc", "status", "slots", "kernel_base", "patches"}


def regular(root, relative):
    """Only ordinary, non-linked files within this checkout."""
    path = root
    for part in relative.split("/"):
        if not part or part in (".", "..") or not re.fullmatch(r"[A-Za-z0-9_.-]+", part):
            raise ValueError(f"invalid path: {relative}")
        path = path / part
        if path.is_symlink() or path.resolve() != path.absolute():
            raise ValueError(f"linked path: {relative}")
    if not path.is_file():
        raise ValueError(f"missing file: {relative}")
    return path


def load(device, root=ROOT):
    if not isinstance(device, str) or not ID.fullmatch(device):
        raise ValueError("expected vendor/codename")
    prefix = f"devices/{device}"
    path = regular(root, f"{prefix}/device.json")
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if (not isinstance(data, dict) or set(data) != FIELDS
            or type(data["schema"]) is not int or data["schema"] != 1
            or data["device"] != device or data["status"] not in ("proposal", "reference")):
        raise ValueError(f"invalid profile identity or schema: {device}")
    if not isinstance(data["slots"], dict) or set(data["slots"]) != {"a", "b"}:
        raise ValueError("two slot descriptions required")
    for value in (data["model"], data["soc"], data["kernel_base"], *data["slots"].values()):
        if not isinstance(value, str) or not value.strip() or not value.isprintable():
            raise ValueError("expected a nonempty, printable description")
    patches = data["patches"]
    if not isinstance(patches, list) or (not patches and data["status"] == "reference"):
        raise ValueError("reference profiles require a patch series")
    seen = set()
    for item in patches:
        if not isinstance(item, dict) or set(item) != {"path", "sha256"}:
            raise ValueError("invalid patch entry")
        name = item["path"]
        if (not isinstance(name, str) or name in seen or not name.endswith(".patch")
                or not name.startswith(("kernel/patches/", f"{prefix}/kernel/"))):
            raise ValueError("duplicate or out-of-scope patch")
        seen.add(name)
        raw = regular(root, name).read_bytes()
        if not raw or hashlib.sha256(raw).hexdigest() != item["sha256"]:
            raise ValueError(f"patch content mismatch: {name}")
    return data


def inventory(root=ROOT):
    return [load(p.parent.relative_to(root / "devices").as_posix(), root)
            for p in sorted((root / "devices").glob("*/*/device.json"))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    inspect = commands.add_parser("check")
    inspect.add_argument("device")
    inspect.add_argument("--json", action="store_true", help="print the checked device manifest")
    args = parser.parse_args()
    try:
        if args.command == "list":
            for profile in inventory():
                print(profile["device"], profile["status"], profile["model"], sep="\t")
            return
        profile = load(args.device)
        if args.json:
            print(json.dumps(profile, ensure_ascii=False, indent=2))
            return
        print(f"{profile['device']} | {profile['status']} | {profile['soc']} | {profile['kernel_base']}")
        for index, item in enumerate(profile["patches"], 1):
            print(f"{index:02d}  {item['path']}")
        print("Manifest and hashes verified. No kernel build or device validation performed.")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
