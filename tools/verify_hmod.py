#!/usr/bin/env python3
"""Verify a built .hmod: layout, manifest, size, SHA-256.

    python3 tools/verify_hmod.py target/horizon-mod/daycounter.hmod [--version 0.1.0]
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import tomllib
import zipfile
from pathlib import Path

MAX_BYTES = 1024 * 1024
REQUIRED = {
    "horizon-mod.toml",
    "data/daycounter/function/load.mcfunction",
    "data/daycounter/function/tick.mcfunction",
    "data/minecraft/tags/function/load.json",
    "data/minecraft/tags/function/tick.json",
}

errors: list[str] = []


def check(path: Path, expected_version: str | None) -> None:
    if not path.is_file():
        errors.append(f"{path} does not exist")
        return
    size = path.stat().st_size
    if size > MAX_BYTES:
        errors.append(f"{path.name} is {size} bytes, over the {MAX_BYTES} byte limit")

    try:
        zf = zipfile.ZipFile(path)
    except zipfile.BadZipFile as exc:
        errors.append(f"{path.name} is not a zip: {exc}")
        return

    with zf:
        names = zf.namelist()
        if zf.testzip() is not None:
            errors.append("archive contains a corrupt file")
        if not names or names[0] != "horizon-mod.toml":
            errors.append("horizon-mod.toml must be the first archive entry")
        for name in names:
            if name.startswith("/") or "\\" in name or ".." in name.split("/"):
                errors.append(f"unsafe path in archive: {name!r}")
            if name.startswith("__MACOSX") or name.endswith(".DS_Store"):
                errors.append(f"junk entry in archive: {name!r}")
        missing = REQUIRED - set(names)
        if missing:
            errors.append(f"archive is missing: {sorted(missing)}")
        if any(n.endswith((".hmod", ".wasm", ".minisig")) for n in names):
            errors.append("archive contains another build artifact")

        if "icon.png" in names:
            info = zf.getinfo("icon.png")
            if info.file_size > 256 * 1024:
                errors.append("icon.png is over 256 KiB")
            if not zf.read("icon.png").startswith(b"\x89PNG\r\n\x1a\n"):
                errors.append("icon.png is not a PNG")

        try:
            meta = tomllib.loads(zf.read("horizon-mod.toml").decode("utf-8"))
        except (KeyError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"archive manifest is unreadable: {exc}")
            return

        if meta.get("id") != "daycounter":
            errors.append(f"archive id is {meta.get('id')!r}")
        if expected_version and meta.get("version") != expected_version:
            errors.append(
                f"archive version {meta.get('version')!r} != expected {expected_version!r}"
            )

    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print(f"file:   {path.name}")
    print(f"size:   {size} bytes")
    print(f"sha256: {digest}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("--version")
    args = parser.parse_args()

    check(Path(args.file), args.version)
    if errors:
        print("verification failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print("verification ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
