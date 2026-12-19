# Android-Ultimate-MultiBoot
# Copyright 2026 Xiaomi15-MultiOS Contributors
#
# Original project:
# https://github.com/Blue-ISE/Android-Ultimate-MultiBoot
# Based on: https://github.com/Blue-ISE/Xiaomi15-MultiOS
#
# SPDX-License-Identifier: Apache-2.0

"""Offline profile discovery, path isolation, and packaging boundaries."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from core.devices import ROOT, inventory, load
from manager import build_ksu_module as package


class DeviceTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.manifest = self.root / "devices/example/demo/device.json"
        self.manifest.parent.mkdir(parents=True)
        self.data = json.loads((ROOT / "devices/device.example.json").read_bytes())
        self.save()

    def save(self):
        self.manifest.write_bytes(json.dumps(self.data).encode())

    def test_dada_series_and_hashes(self):
        profiles = {p["device"]: p for p in inventory()}
        dada = profiles["xiaomi/dada"]
        self.assertEqual(dada["status"], "reference")
        names = [Path(item["path"]).name.split("-", 2)[:2] for item in dada["patches"]]
        growth = (ROOT / "tests/host/test_backing_core.py").exists()
        expected = [["P1", "0001"], ["P2", "0001"], ["P10", "0002"]]
        expected += [["P16", f"{i:04d}"] for i in range(1, 9 if growth else 6)]
        self.assertEqual(names, expected)

    def test_proposal_can_be_listed_without_a_device_driver(self):
        self.assertEqual(inventory(self.root), [self.data])
        self.assertEqual(self.data["status"], "proposal")
        with self.assertRaises(ValueError):
            package.build("example/demo")

    def test_device_local_patch_is_scoped(self):
        name = "devices/example/demo/kernel/demo.patch"
        f = self.root / name
        f.parent.mkdir()
        f.write_bytes(b"synthetic source\n")
        self.data["patches"] = [{"path": name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}]
        self.save()
        self.assertEqual(load("example/demo", self.root), self.data)
        f.write_bytes(b"different source\n")
        with self.assertRaisesRegex(ValueError, "content mismatch"):
            load("example/demo", self.root)

    def test_no_foreign_or_traversing_patch(self):
        for path in ("devices/other/peer/kernel/x.patch", "kernel/patches/../other.patch",
                     "kernel/patches/x.txt", "C:/other.patch", "/tmp/test.patch"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.data["patches"] = [{"path": path, "sha256": "0" * 64}]
                self.save()
                load("example/demo", self.root)

    def test_wrong_identity_and_invalid_keys(self):
        for field, value in (("device", "other/demo"), ("status", "supported"),
                             ("slots", {"a": "one"}), ("schema", True),
                             ("serial", "synthetic"), ("status", "reference")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.manifest.write_bytes(json.dumps({**self.data, field: value}).encode())
                load("example/demo", self.root)
        self.manifest.write_bytes(b'{"device":"a/b","device":"a/b"}')
        with self.assertRaisesRegex(ValueError, "duplicate"):
            load("example/demo", self.root)

    def test_unknown_target_never_builds(self):
        with patch.object(package, "OUT", self.root / "out"):
            for target in ("", "xiaomi/dada/..", "xiaomi/unknown", "google/example", "../dada"):
                with self.subTest(target=target), self.assertRaises(ValueError):
                    package.build(target)
            self.assertFalse(package.OUT.exists())

    def test_device_guards_still_present(self):
        files = package.module_files("xiaomi/dada")
        for path in ("customize.sh", "lib/bootcontrol.sh"):
            self.assertIn(b'getprop ro.product.device)" = dada', files[path])
        self.assertIn(b"author=Xiaomi15-MultiOS Contributors", files["module.prop"])
