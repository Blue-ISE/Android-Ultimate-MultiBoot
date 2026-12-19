# Android-Ultimate-MultiBoot
# Copyright 2026 Xiaomi15-MultiOS Contributors
#
# Original project:
# https://github.com/Blue-ISE/Android-Ultimate-MultiBoot
# Based on: https://github.com/Blue-ISE/Xiaomi15-MultiOS
#
# SPDX-License-Identifier: Apache-2.0

"""Package only reviewed device adapters. Never install or select a boot slot."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import zipfile

from core.devices import ROOT, load, regular

OUT = ROOT / "out/ksu"
COMMON = (
    "action.sh", "switchctl.sh", "webroot/index.html", "webroot/kernelsu.js",
    "webroot/style.css", "third_party/IBootControl.aidl",
    "third_party/LICENSE.Apache-2.0", "third_party/NOTICE.md", "third_party/sources.json",
)
ADAPTER = ("customize.sh", "lib/bootcontrol.sh", "module.prop", "webroot/main.js")
# A manifest alone never opts another device into the Xiaomi controller.
REVIEWED = {"xiaomi/dada"}


def module_files(device):
    if device not in REVIEWED or load(device)["status"] != "reference":
        raise ValueError("no reviewed switch adapter for this device")
    files = {}
    for prefix, members in (("manager/ksu", COMMON), (f"devices/{device}/ksu", ADAPTER)):
        for name in members:
            data = regular(ROOT, f"{prefix}/{name}").read_bytes()
            if name in files or b"\r\n" in data:
                raise ValueError(f"duplicate entry or non-LF input: {name}")
            files[name] = data
    pins = json.loads(files["third_party/sources.json"])["files"]
    if set(pins) != {"webroot/kernelsu.js", "third_party/IBootControl.aidl",
                     "third_party/LICENSE.Apache-2.0"}:
        raise ValueError("unexpected third-party manifest")
    for name, expected in pins.items():
        if hashlib.sha256(files[name]).hexdigest() != expected["sha256"]:
            raise ValueError(f"source pin mismatch: {name}")
    return files


def build(device):
    files = module_files(device)
    properties = dict(line.split("=", 1) for line in files["module.prop"].decode().splitlines()
                      if "=" in line)
    folder = OUT / device
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "switch.zip"
    entries = {}
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 9, 0, 0, 0))
            info.create_system = 3
            mode = 0o755 if name.endswith(".sh") else 0o644
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)
            entries[name] = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    manifest = dict(device=device, version=properties["version"], zip=target.name,
                    bytes=target.stat().st_size, sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                    files=entries)
    (folder / "package.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode())
    print(json.dumps({k: v for k, v in manifest.items() if k != "files"}, indent=2))
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", required=True, choices=sorted(REVIEWED))
    build(parser.parse_args().device)
