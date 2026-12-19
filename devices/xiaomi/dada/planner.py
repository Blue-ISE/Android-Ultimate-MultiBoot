# Android-Ultimate-MultiBoot
# Copyright 2026 Xiaomi15-MultiOS Contributors
#
# Original project:
# https://github.com/Blue-ISE/Android-Ultimate-MultiBoot
# Based on: https://github.com/Blue-ISE/Xiaomi15-MultiOS
#
# SPDX-License-Identifier: Apache-2.0

"""只读校验输入并列出安装阶段；绝不生成或执行刷写命令。"""
from pathlib import Path
import re

from core.files import file_digest, safe_path


SLOT_ROLES = {"boot", "init_boot", "vendor_boot", "dtbo", "vbmeta", "vbmeta_system",
              "recovery", "logical_images"}
IMPLEMENTATION_BLOCKERS = [
    "device_executor_not_implemented",
    "device_layout_and_rollback_not_validated",
    "android_wrapped_keys_and_two_boots_not_validated",
    "all_writer_capacity_enforcement_not_implemented",
]


def build_plan(manifest, root, mode="install", slot=None):
    if mode not in {"install", "update"} or (mode == "update" and slot not in {"a", "b"}):
        raise ValueError("update requires an explicit a/b target slot")
    if mode == "install" and slot is not None:
        raise ValueError("initial install always covers both slots")
    if (not isinstance(manifest, dict) or set(manifest) != {"schema", "device", "artifacts"} or
            type(manifest["schema"]) is not int or manifest["schema"] != 1 or
            manifest["device"] != "dada" or not isinstance(manifest["artifacts"], list)):
        raise ValueError("unsupported deployment manifest")
    if not Path(root).is_dir():
        raise ValueError("input root must be a directory")
    found = set()
    files = []
    for item in manifest["artifacts"]:
        if not isinstance(item, dict) or set(item) != {"slot", "role", "path", "bytes", "sha256"}:
            raise ValueError("invalid artifact record")
        s, role = item["slot"], item["role"]
        if not isinstance(s, str) or not isinstance(role, str):
            raise ValueError("slot and role must be strings")
        if not ((s in {"a", "b"} and role in SLOT_ROLES) or (s == "shared" and role == "maintenance")):
            raise ValueError("unsupported or unsafe artifact role")
        key = s + ":" + role
        if key in found:
            raise ValueError("duplicate slot/role")
        found.add(key)
        if (type(item["bytes"]) is not int or not 0 < item["bytes"] <= 16 * 1024**3 or
                not isinstance(item["sha256"], str) or not re.fullmatch("[0-9a-f]{64}", item["sha256"])):
            raise ValueError("invalid artifact size or SHA256")
        path = safe_path(root, item["path"])
        # An update may consume a full catalog but only checks the selected slot and maintenance.
        if mode == "update" and s not in {slot, "shared"}:
            continue
        record = dict(item, verified=False)
        try:
            size, sha = file_digest(path, root=root)
            record.update(actual_bytes=size, actual_sha256=sha,
                          verified=size == item["bytes"] and sha == item["sha256"])
            if not record["verified"]:
                record["error"] = "content_mismatch"
        except FileNotFoundError:
            record["error"] = "file_missing"
        except OSError:
            record["error"] = "file_unreadable"
        files.append(record)
    slots = ("a", "b") if mode == "install" else (slot,)
    required = {s + ":" + role for s in slots for role in SLOT_ROLES} | {"shared:maintenance"}
    missing = sorted(required - found)
    blockers = ["missing_input:" + key for key in missing]
    blockers += ["invalid_input:" + x["slot"] + ":" + x["role"] for x in files if not x["verified"]]
    inputs_complete = not blockers
    blockers += IMPLEMENTATION_BLOCKERS
    stages = [dict(id="validate_inputs", scope="read_only"),
              dict(id="capture_current_snapshot", scope="read_only")]
    if mode == "install":
        stages += [dict(id="prepare_layout", scope="both"),
                   dict(id="install_slot_a", scope="a"), dict(id="install_slot_b", scope="b"),
                   dict(id="initialize_shared_pool", scope="both"),
                   dict(id="initialize_encryption_a", scope="a"),
                   dict(id="initialize_encryption_b", scope="b"),
                   dict(id="verify_two_boots_and_rescue", scope="both")]
    else:
        stages += [dict(id="update_logical_images", scope=slot),
                   dict(id="update_boot_chain", scope=slot), dict(id="verify_target_boot", scope=slot)]
    return dict(schema=1, device="dada", status="BLOCKED", mode=mode, slot=slot,
                data_action="recreate_both" if mode == "install" else "preserve_both",
                inputs_complete=inputs_complete, execution_supported=False, deployable=False,
                missing_inputs=missing, blockers=blockers, checked_files=files, stages=stages)
