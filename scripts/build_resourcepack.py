#!/usr/bin/env python3
"""Build a deterministic Minecraft resource-pack zip from a source folder.

The source folder must contain pack.mcmeta and assets/ at its top level.
Example: --source map  (map/pack.mcmeta, map/assets/minecraft/...)
The zip root will contain pack.mcmeta and assets/, not the map/ folder.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

EXCLUDED_NAMES = {".DS_Store", ".gitkeep", "Thumbs.db"}
EXCLUDED_DIRS = {"__MACOSX", ".git"}


def collect_files(source: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(source.rglob("*")):
        rel = path.relative_to(source)
        if any(part in EXCLUDED_DIRS for part in rel.parts):
            continue
        if path.is_symlink():
            resolved = path.resolve()
            if source.resolve() not in resolved.parents and resolved != source.resolve():
                raise SystemExit(f"symlink escapes source folder: {rel}")
        if path.is_file() and path.name not in EXCLUDED_NAMES:
            files.append(path)
    return files


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="map", help="pack source folder")
    parser.add_argument(
        "--output",
        default="dist/ndschoolmcmap-resourcepack.zip",
        help="zip file to write",
    )
    parser.add_argument(
        "--sha1-output",
        default="dist/ndschoolmcmap-resourcepack.sha1.txt",
        help="file to write the zip SHA-1 into",
    )
    args = parser.parse_args()

    source = Path(args.source)
    output = Path(args.output)
    sha1_output = Path(args.sha1_output)

    pack_mcmeta = source / "pack.mcmeta"
    if not pack_mcmeta.is_file():
        print(f"error: {pack_mcmeta} not found", file=sys.stderr)
        print("pack.mcmeta must be directly inside the source folder", file=sys.stderr)
        return 1
    if not (source / "assets").is_dir():
        print(f"error: {source / 'assets'} not found", file=sys.stderr)
        return 1
    try:
        json.loads(pack_mcmeta.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"error: pack.mcmeta is not valid JSON: {exc}", file=sys.stderr)
        return 1

    files = collect_files(source)
    if not files:
        print("error: no files to pack", file=sys.stderr)
        return 1

    output.parent.mkdir(parents=True, exist_ok=True)
    # Deterministic zip: sorted entries, fixed timestamps and permissions,
    # so the SHA-1 only changes when the pack contents actually change.
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in files:
            rel = path.relative_to(source).as_posix()
            info = zipfile.ZipInfo(rel, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, path.read_bytes())

    sha1 = hashlib.sha1(output.read_bytes()).hexdigest()
    sha1_output.parent.mkdir(parents=True, exist_ok=True)
    sha1_output.write_text(sha1 + "\n", encoding="utf-8")

    print(f"built {output} ({output.stat().st_size} bytes, {len(files)} files)")
    print(f"sha1 {sha1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
