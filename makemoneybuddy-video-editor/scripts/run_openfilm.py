#!/usr/bin/env python3
"""Run the exact OpenFilm version installed by setup.py."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path


override = os.environ.get("MAKEMONEYBUDDY_CACHE") or os.environ.get("VIDEO_EDITOR_CACHE")
CACHE = Path(override) if override else None
if CACHE is None:
    if os.name == "nt":
        CACHE = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "makemoneybuddy-video-editor"
    elif sys.platform == "darwin":
        CACHE = Path.home() / "Library" / "Caches" / "makemoneybuddy-video-editor"
    else:
        CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "makemoneybuddy-video-editor"

CLI = CACHE / "openfilm" / "node_modules" / "openfilm" / "bin" / "openfilm.mjs"


def main() -> None:
    if CLI.exists():
        raise SystemExit(subprocess.call(["node", str(CLI), *sys.argv[1:]]))
    system = shutil.which("openfilm")
    if system:
        raise SystemExit(subprocess.call([system, *sys.argv[1:]]))
    raise SystemExit("OpenFilm 尚未安装。先运行：python3 scripts/setup.py --install")


if __name__ == "__main__":
    main()
