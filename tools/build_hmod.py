#!/usr/bin/env python3
"""Pack the content mod into target/horizon-mod/<id>.hmod.

Deterministic on purpose: same sources -> byte-identical archive, on any machine
and any run. No SDK, no compiler, no network. CI runs this; do not run it to
publish from a laptop (see rules.md).
"""

from __future__ import annotations

import sys
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "target" / "horizon-mod"
FIXED_TIME = (1980, 1, 1, 0, 0, 0)
FILE_MODE = 0o100644


def sources(manifest: str) -> list[tuple[str, bytes]]:
    files: list[tuple[str, bytes]] = [("horizon-mod.toml", (ROOT / manifest).read_bytes())]
    icon = ROOT / "icon.png"
    if icon.is_file():
        files.append(("icon.png", icon.read_bytes()))
    for top in ("assets", "data"):
        base = ROOT / top
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.name.startswith("."):
                continue
            files.append((path.relative_to(ROOT).as_posix(), path.read_bytes()))
    return files


def build() -> Path:
    manifest = (ROOT / "horizon-mod.toml").read_text(encoding="utf-8")
    meta = tomllib.loads(manifest)
    mod_id = meta["id"]
    version = meta["version"]

    entries = sources("horizon-mod.toml")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{mod_id}.hmod"

    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name, data in entries:
            info = zipfile.ZipInfo(name, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = FILE_MODE << 16
            zf.writestr(info, data)

    print(f"built {out.relative_to(ROOT)} ({out.stat().st_size} bytes, {mod_id} {version})")
    return out


if __name__ == "__main__":
    try:
        build()
    except (KeyError, FileNotFoundError) as exc:
        print(f"build failed: {exc}", file=sys.stderr)
        sys.exit(1)
