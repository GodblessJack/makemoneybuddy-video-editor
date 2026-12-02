#!/usr/bin/env python3
"""Create one portable ZIP containing the skill and its vendored source."""

from __future__ import annotations

import argparse
import hashlib
import os
import stat
import zipfile
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
EXCLUDED_NAMES = {".DS_Store", "__pycache__", ".pytest_cache", ".git", ".runtime"}


def iter_files(root: Path):
    for path in sorted(root.rglob("*")):
        if any(part in EXCLUDED_NAMES for part in path.relative_to(root).parts):
            continue
        if path.is_file() and path.suffix not in {".pyc"}:
            yield path


def add_file(archive: zipfile.ZipFile, source: Path, arcname: Path) -> None:
    info = zipfile.ZipInfo(str(arcname))
    info.date_time = (2026, 1, 1, 0, 0, 0)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = (stat.S_IMODE(source.stat().st_mode) & 0xFFFF) << 16
    archive.writestr(info, source.read_bytes())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("-o", "--output")
    args = parser.parse_args()
    output = Path(args.output).expanduser().resolve() if args.output else SKILL.parent / f"{SKILL.name}.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w") as archive:
        for source in iter_files(SKILL):
            add_file(archive, source, Path(SKILL.name) / source.relative_to(SKILL))
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    print(f"{output}")
    print(f"bytes={output.stat().st_size}")
    print(f"sha256={digest}")


if __name__ == "__main__":
    main()
