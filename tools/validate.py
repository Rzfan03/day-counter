#!/usr/bin/env python3
"""Validate the Day Counter source tree. Read-only; never builds anything.

Run from the repository root:  python3 tools/validate.py [--tag vX.Y.Z]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_KEYS = {
    "id",
    "name",
    "version",
    "description",
    "authors",
    "api",
    "side",
    "capabilities",
}
OPTIONAL_KEYS = {"license", "homepage", "issues", "namespaces"}
REQUIRED_FILES = [
    "horizon-mod.toml",
    "data/daycounter/function/load.mcfunction",
    "data/daycounter/function/tick.mcfunction",
    "data/minecraft/tags/function/load.json",
    "data/minecraft/tags/function/tick.json",
]
ID_RE = re.compile(r"^[a-z0-9_]{1,64}$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
SIDES = {"client", "both", "server"}

errors: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def load_manifest() -> dict:
    path = ROOT / "horizon-mod.toml"
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail("horizon-mod.toml is missing")
    except tomllib.TOMLDecodeError as exc:
        fail(f"horizon-mod.toml is not valid TOML: {exc}")
    return {}


def check_manifest(m: dict) -> None:
    unknown = set(m) - REQUIRED_KEYS - OPTIONAL_KEYS
    if unknown:
        fail(f"unknown manifest keys (the launcher refuses them): {sorted(unknown)}")
    missing = REQUIRED_KEYS - set(m)
    if missing:
        fail(f"missing manifest keys: {sorted(missing)}")
        return

    if not isinstance(m["id"], str) or not ID_RE.match(m["id"]):
        fail("id must be 1-64 chars of a-z, 0-9, _")
    if m["id"] != "daycounter":
        fail(f"id is {m['id']!r}; this project's id is 'daycounter' and must not change")

    if not isinstance(m["name"], str) or not m["name"].strip():
        fail("name must be a non-empty string")
    if not isinstance(m["version"], str) or not VERSION_RE.match(m["version"]):
        fail("version must be MAJOR.MINOR.PATCH")
    if not isinstance(m["description"], str) or not m["description"].strip():
        fail("description must be a non-empty string")
    if (
        not isinstance(m["authors"], list)
        or not m["authors"]
        or not all(isinstance(a, str) and a.strip() for a in m["authors"])
    ):
        fail("authors must be a non-empty list of strings")
    if m["api"] != "0.2":
        fail(f"api must be \"0.2\", got {m['api']!r}")
    if m["side"] not in SIDES:
        fail(f"side must be one of {sorted(SIDES)}, got {m['side']!r}")
    if m["capabilities"] != ["registries"]:
        fail("capabilities must be [\"registries\"]")
    if "license" in m and m["license"] != "MIT":
        fail("license must stay MIT for this project")


def check_files() -> None:
    for rel in REQUIRED_FILES:
        p = ROOT / rel
        if not p.is_file():
            fail(f"missing file: {rel}")
        elif p.stat().st_size == 0:
            fail(f"empty file: {rel}")

    for rel in (
        "data/minecraft/tags/function/load.json",
        "data/minecraft/tags/function/tick.json",
    ):
        p = ROOT / rel
        if not p.is_file():
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            fail(f"{rel} is not valid JSON: {exc}")
            continue
        values = data.get("values")
        if not isinstance(values, list) or not values:
            fail(f"{rel}: values must be a non-empty list")
            continue
        for value in values:
            if not isinstance(value, str) or ":" not in value:
                fail(f"{rel}: bad function id {value!r}")
                continue
            ns, fn = value.split(":", 1)
            target = ROOT / "data" / ns / "function" / f"{fn}.mcfunction"
            if not target.is_file():
                fail(f"{rel} references missing function {value}")

    for fn in (ROOT / "data").rglob("*.mcfunction"):
        for no, line in enumerate(fn.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and "\t" in line:
                fail(f"{fn.relative_to(ROOT)}:{no} contains a tab")


def check_tag(expected: str | None, m: dict) -> None:
    if expected is None:
        return
    if not expected.startswith("v"):
        fail(f"tag {expected!r} must start with 'v'")
        return
    version = expected[1:]
    if version != m.get("version"):
        fail(f"tag {expected} does not match manifest version {m.get('version')!r}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", help="release tag, for example v0.1.0")
    args = parser.parse_args()

    if (ROOT / "target").exists():
        fail("target/ exists; artifacts belong in CI, not in the source tree")

    for pattern in ("*.hmod", "*.wasm", "*.minisig", "SHA256SUMS"):
        for stray in ROOT.glob(pattern):
            fail(f"build artifact committed: {stray.name}")

    manifest = load_manifest()
    if manifest:
        check_manifest(manifest)
    check_files()
    check_tag(args.tag, manifest)

    if errors:
        print("validation failed:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"validation ok: {manifest['id']} {manifest['version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
