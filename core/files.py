# Android-Ultimate-MultiBoot
# Copyright 2026 Xiaomi15-MultiOS Contributors
#
# Original project:
# https://github.com/Blue-ISE/Android-Ultimate-MultiBoot
# Based on: https://github.com/Blue-ISE/Xiaomi15-MultiOS
#
# SPDX-License-Identifier: Apache-2.0

"""Regular-file checks shared by offline tools."""
import hashlib
from contextlib import contextmanager
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import stat

def safe_path(root, relative):
    """限定普通目录树内的文件；不跟随链接或Windows reparse对象。"""
    if not isinstance(relative, str) or not relative or "\\" in relative or ":" in relative:
        raise ValueError("a canonical relative POSIX path is required")
    path = PurePosixPath(relative)
    if (path.is_absolute() or PureWindowsPath(relative).drive or
            any(p in {".", "..", ""} for p in relative.split("/"))):
        raise ValueError("path must remain inside the input root")
    root = Path(root)
    # Also reject links in the supplied root's ancestor chain.
    current = Path(root.absolute().anchor)
    for part in root.absolute().parts[1:] + path.parts:
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError("symlink or reparse input is forbidden")
    target = root.absolute().joinpath(*path.parts)
    if target.exists() and not target.is_file():
        raise ValueError("input must be a regular file")
    return target


def _opened_path(descriptor):
    """从实际打开的内核文件对象取得路径，不重新解析输入路径。"""
    if os.name == "nt":
        import ctypes
        import msvcrt
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        query = kernel.GetFinalPathNameByHandleW
        query.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32]
        query.restype = ctypes.c_uint32
        buffer = ctypes.create_unicode_buffer(32768)
        count = query(msvcrt.get_osfhandle(descriptor), buffer, len(buffer), 0)
        if not 0 < count < len(buffer):
            raise ValueError("cannot resolve opened file handle")
        name = buffer.value
        if name.startswith("\\\\?\\UNC\\"):
            name = "\\\\" + name[8:]
        elif name.startswith("\\\\?\\"):
            name = name[4:]
    else:
        name = os.readlink("/proc/self/fd/" + str(descriptor))
        if name.endswith(" (deleted)"):
            raise ValueError("input was unlinked while open")
    return Path(name)


@contextmanager
def _regular_stream(path, root):
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) |
                         getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0))
    with os.fdopen(descriptor, "rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("input must be a regular file")
        # Keep the nominal boundary lexical: resolving a newly swapped root could widen it.
        expected = Path(os.path.abspath(path))
        boundary = Path(os.path.abspath(root))
        actual = _opened_path(stream.fileno())
        if actual != expected or not actual.is_relative_to(boundary):
            raise ValueError("opened file differs from the validated path or root")
        yield stream, before
        after = os.fstat(stream.fileno())
        stamp = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)
        if stamp(before) != stamp(after) or _opened_path(stream.fileno()) != actual:
            raise ValueError("input changed while reading")


def file_digest(path, *, root=None):
    with _regular_stream(path, root if root is not None else Path(path).parent) as (stream, info):
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
        return info.st_size, sha


def read_verified_bytes(path, root, expected_sha256, expected_bytes=None):
    """返回实际通过摘要校验的同一份有界字节，供解析使用。"""
    limit = expected_bytes if expected_bytes is not None else 1024 * 1024
    with _regular_stream(path, root) as (stream, info):
        data = stream.read(limit + 1)
        if (len(data) > limit or (expected_bytes is not None and len(data) != expected_bytes) or
                hashlib.sha256(data).hexdigest() != expected_sha256):
            raise ValueError("parsed bytes do not match pinned evidence")
        return data
