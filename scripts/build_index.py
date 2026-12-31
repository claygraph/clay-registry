#!/usr/bin/env python3
"""Validate packages/** entries and build or check index.json."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

REQUIRED_KEYS = (
    "id", "displayName", "version", "license", "description",
    "publisher", "trustTier", "repository", "minHostAbi",
    "capabilities", "permissions", "abiInterfaces", "tags",
)
VALID_TIERS = {"official", "verified", "community"}


def build_index(root: Path) -> dict:
    entries = []
    seen_ids: set[str] = set()
    for path in sorted((root / "packages").rglob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for key in REQUIRED_KEYS:
            if key not in data:
                raise AssertionError(f"{path}: missing required key '{key}'")
        pkg_id = data["id"]
        if not re.fullmatch(r"[a-z][a-z0-9_-]*(\.[a-z][a-z0-9_-]*)+", pkg_id):
            raise AssertionError(f"{path}: invalid package id '{pkg_id}'")
        if pkg_id in seen_ids:
            raise AssertionError(f"{path}: duplicate package id '{pkg_id}'")
        seen_ids.add(pkg_id)
        if data["trustTier"] not in VALID_TIERS:
            raise AssertionError(f"{path}: invalid trustTier '{data['trustTier']}'")
        if not data["repository"].startswith("https://github.com/"):
            raise AssertionError(f"{path}: repository must be an HTTPS GitHub URL")
        for ui_field in ("displayName", "description"):
            val = data.get(ui_field, "")
            if isinstance(val, str) and re.search(r"\bMIT\b", val, re.IGNORECASE):
                raise AssertionError(f"{path}: UI field '{ui_field}' contains forbidden 'MIT' wording")
        for iface in data.get("abiInterfaces", []):
            if re.search(r"\.v\d+$", iface):
                raise AssertionError(f"{path}: legacy versioned interface ID '{iface}'")
        entries.append(data)
    entries.sort(key=lambda e: e["id"])
    return {
        "schemaVersion": 1,
        "registry": "https://github.com/claygraph/clay-registry",
        "packages": entries,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    rendered = json.dumps(build_index(root), indent=2) + "\n"
    index_path = root / "index.json"
    if args.check:
        if not index_path.is_file() or index_path.read_text(encoding="utf-8") != rendered:
            raise SystemExit("index.json is stale; run python3 scripts/build_index.py")
        print(f"Registry index.json is valid ({len(json.loads(rendered)['packages'])} packages).")
        return 0
    index_path.write_text(rendered, encoding="utf-8", newline="\n")
    print(f"Wrote {index_path} ({len(json.loads(rendered)['packages'])} packages).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
