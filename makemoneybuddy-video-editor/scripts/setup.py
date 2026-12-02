#!/usr/bin/env python3
"""Check and install the runtimes used by the MakeMoneybuddy video skill."""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import traceback
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
VENDOR = SKILL / "vendor" / "skills"
BASE = VENDOR / "cangshu-koubo-wudongxiao"
MOTION = VENDOR / "cangshu-koubo-motion-edit"
OPENFILM_VERSION = "0.5.2"
MODEL = "mlx-community/whisper-large-v3-turbo"


def default_cache() -> Path:
    override = os.environ.get("MAKEMONEYBUDDY_CACHE") or os.environ.get("VIDEO_EDITOR_CACHE")
    if override:
        return Path(override).expanduser().resolve()
    if os.name == "nt":
        return Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "makemoneybuddy-video-editor"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Caches" / "makemoneybuddy-video-editor"
    return Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "makemoneybuddy-video-editor"


CACHE = default_cache()
VENV = CACHE / "venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
OPENFILM_PREFIX = CACHE / "openfilm"
OPENFILM_BIN = OPENFILM_PREFIX / "node_modules" / "openfilm" / "bin" / "openfilm.mjs"
REMOTION_CACHE = CACHE / "remotion-cache"
REMOTION_PREWARM = REMOTION_CACHE / "template"
SFX = CACHE / "sfx"
STATE = CACHE / "state.json"


def full_mac() -> bool:
    return sys.platform == "darwin" and platform.machine().lower() in {"arm64", "aarch64"}


def run(cmd: list[str], *, cwd: Path | None = None, timeout: int = 1800) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(x) for x in cmd],
        cwd=str(cwd) if cwd else None,
        text=True,
        capture_output=True,
        timeout=timeout,
    )


def command_path(name: str) -> str | None:
    return shutil.which(name)


def version_of(name: str) -> str | None:
    if not command_path(name):
        return None
    args = {
        "ffmpeg": ["-version"],
        "ffprobe": ["-version"],
        "node": ["--version"],
        "npm": ["--version"],
        "uv": ["--version"],
        "swiftc": ["--version"],
    }.get(name, ["--version"])
    try:
        r = run([name, *args], timeout=15)
        line = (r.stdout or r.stderr).strip().splitlines()
        return line[0] if line else None
    except Exception:
        return None


def python_ready() -> bool:
    if not PYTHON.exists():
        return False
    code = "import cv2, numpy, scipy, PIL, mlx_whisper"
    return run([PYTHON, "-c", code], timeout=30).returncode == 0


def openfilm_package_ready() -> bool:
    return OPENFILM_BIN.exists()


def openfilm_browser_path() -> Path | None:
    if not openfilm_package_ready() or not command_path("node"):
        return None
    script = (
        "const p=require(" + json.dumps(str(OPENFILM_PREFIX / 'node_modules' / 'playwright-core')) + ");"
        "process.stdout.write(p.chromium.executablePath())"
    )
    try:
        r = run(["node", "-e", script], timeout=20)
        if r.returncode != 0:
            return None
        return Path(r.stdout.strip())
    except Exception:
        return None


def system_openfilm_status() -> dict:
    command = command_path("openfilm")
    if not command:
        return {"path": None, "version": None, "ready": False}
    try:
        r = run([command, "doctor"], timeout=45)
        output = r.stdout + r.stderr
        match = re.search(r"OpenFilm\s+([0-9][0-9.]*)", output)
        browser_line = next((line for line in output.splitlines() if "Browser" in line), "")
        ready = r.returncode == 0 and "✓ Browser" in browser_line
        return {
            "path": command,
            "version": match.group(1) if match else None,
            "ready": ready,
            "browser": browser_line.strip() or None,
        }
    except Exception as exc:
        return {"path": command, "version": None, "ready": False, "error": str(exc)}


def choose_openfilm() -> dict:
    system = system_openfilm_status()
    if system["ready"]:
        return {**system, "source": "system"}
    managed_browser = openfilm_browser_path()
    if openfilm_package_ready() and managed_browser and managed_browser.exists():
        return {
            "path": str(OPENFILM_BIN),
            "version": OPENFILM_VERSION,
            "ready": True,
            "browser": str(managed_browser),
            "source": "managed",
        }
    if system["path"]:
        return system
    return {
        "path": str(OPENFILM_BIN) if openfilm_package_ready() else None,
        "version": OPENFILM_VERSION if openfilm_package_ready() else None,
        "ready": False,
        "source": "managed" if openfilm_package_ready() else None,
    }


def remotion_ready() -> bool:
    manifest = REMOTION_PREWARM / "node_modules" / "remotion" / "package.json"
    if not manifest.exists():
        return False
    try:
        return json.loads(manifest.read_text())["version"] == "4.0.520"
    except Exception:
        return False


def model_ready() -> bool:
    root = Path.home() / ".cache" / "huggingface" / "hub" / "models--mlx-community--whisper-large-v3-turbo" / "snapshots"
    if not root.is_dir():
        return False
    return any(p.is_file() and p.stat().st_size > 10_000_000 for p in root.rglob("*"))


def sfx_ready() -> bool:
    checker = MOTION / "scripts" / "fetch_sfx_library.py"
    if not checker.exists() or not PYTHON.exists():
        return False
    return run([PYTHON, checker, SFX, "--check"], timeout=30).returncode == 0


def check() -> dict:
    machine = platform.machine().lower()
    plat = "macos" if sys.platform == "darwin" else "windows" if os.name == "nt" else "linux"
    full_mac = plat == "macos" and machine in {"arm64", "aarch64"}
    commands = {name: {"path": command_path(name), "version": version_of(name)} for name in ["ffmpeg", "ffprobe", "node", "npm", "uv", "swiftc"]}
    sources_ok = all((path / "SKILL.md").exists() for path in [BASE, MOTION])
    py_ok = python_ready() if full_mac else False
    openfilm = choose_openfilm()
    remotion_ok = remotion_ready()
    model_ok = model_ready() if full_mac else False
    sfx_ok = sfx_ready() if full_mac else False

    ready_for: list[str] = []
    if openfilm["ready"]:
        ready_for.append("motion")
    if full_mac and sources_ok and py_ok and model_ok:
        ready_for.append("clean_cut")
    if full_mac and all(commands[x]["path"] for x in ["ffmpeg", "ffprobe", "node", "npm", "uv", "swiftc"]) and py_ok and remotion_ok and sfx_ok and model_ok:
        ready_for.append("cangshu_motion")

    missing: list[dict] = []
    for name, info in commands.items():
        if not info["path"]:
            missing.append({"component": name, "why": "系统命令不在 PATH", "action": system_hint(name)})
    if not sources_ok:
        missing.append({"component": "vendored sources", "why": "固定版本的口播源码不完整", "action": "重新解压完整 skill 包"})
    if full_mac and not py_ok:
        missing.append({"component": "python runtime", "why": "口播剪辑的 Python 依赖未安装", "action": "setup.py --install --all"})
    if full_mac and not model_ok:
        missing.append({"component": "whisper model", "why": "本地转写模型未下载", "action": "setup.py --install --with-model"})
    if not openfilm["ready"]:
        why = "已有的 OpenFilm 缺少可渲染浏览器" if openfilm.get("path") else "没有可用的 OpenFilm 命令"
        missing.append({"component": "OpenFilm", "why": why, "action": "setup.py --install"})
    if full_mac and not remotion_ok:
        missing.append({"component": "Remotion cache", "why": "苍述 3:4 动效依赖未预热", "action": "setup.py --install --with-remotion"})
    if full_mac and not sfx_ok:
        missing.append({"component": "SFX library", "why": "苍述关键音效素材未准备", "action": "setup.py --install --with-sfx"})

    required = ["clean_cut", "motion", "cangshu_motion"]
    return {
        "platform": plat,
        "machine": machine,
        "full_mac": full_mac,
        "cache": str(CACHE),
        "python": str(PYTHON) if PYTHON.exists() else None,
        "ready_for": ready_for,
        "ready_full_mac": all(x in ready_for for x in required),
        "missing": missing,
        "paths": {
            "openfilm_cli": openfilm.get("path"),
            "remotion_cache": str(REMOTION_CACHE),
            "sfx": str(SFX),
        },
        "openfilm": openfilm,
        "env": {
            "KOUBO_BASE_SK": str(BASE / "scripts"),
            "KOUBO_REMOTION_CACHE": str(REMOTION_CACHE),
            "KOUBO_SFX_LIB": str(SFX),
        },
        "commands": commands,
    }


def system_hint(name: str) -> str:
    if sys.platform == "darwin":
        if name == "swiftc":
            return "安装 Xcode Command Line Tools：xcode-select --install"
        if name in {"ffmpeg", "ffprobe", "uv"}:
            return f"用 Homebrew 安装 {name}"
        return "安装 Node.js 22+"
    if os.name == "nt":
        if name in {"ffmpeg", "ffprobe"}:
            return "winget install ffmpeg"
        return "安装 Node.js 22+；口播完整链路另需后续 Windows 适配"
    return f"安装 {name}"


def install_python() -> None:
    if not full_mac():
        print("跳过 MLX Python 环境：完整口播剪辑当前只支持 macOS Apple Silicon。")
        return
    if not command_path("uv"):
        raise RuntimeError("缺少 uv，无法创建 Python 环境。")
    CACHE.mkdir(parents=True, exist_ok=True)
    r = run(["uv", "venv", "-p", "3.12", VENV])
    if r.returncode != 0:
        raise RuntimeError(r.stderr or r.stdout)
    r = run(["uv", "pip", "install", "--python", PYTHON, "mlx-whisper", "opencv-python-headless<5", "numpy", "scipy", "pillow"])
    if r.returncode != 0:
        raise RuntimeError(r.stderr or r.stdout)


def install_openfilm() -> None:
    current = system_openfilm_status()
    if current["ready"]:
        print(f"复用已有 OpenFilm {current.get('version') or ''}：{current['path']}")
        return
    if openfilm_package_ready():
        browser = openfilm_browser_path()
        if browser and browser.exists():
            print(f"复用已安装的托管 OpenFilm：{OPENFILM_PREFIX}")
            return
    if not command_path("npm") or not command_path("node"):
        raise RuntimeError("缺少 Node.js/npm。")
    OPENFILM_PREFIX.mkdir(parents=True, exist_ok=True)
    r = run(["npm", "install", "--prefix", OPENFILM_PREFIX, "--no-audit", "--no-fund", f"openfilm@{OPENFILM_VERSION}"])
    if r.returncode != 0:
        raise RuntimeError(r.stderr or r.stdout)
    browser = openfilm_browser_path()
    if browser and browser.exists():
        return
    cli = OPENFILM_PREFIX / "node_modules" / "playwright-core" / "cli.js"
    if not cli.exists():
        raise RuntimeError("OpenFilm 已安装，但找不到 Playwright 浏览器安装器。")
    r = run(["node", cli, "install", "chromium-headless-shell"], timeout=1800)
    if r.returncode != 0:
        raise RuntimeError(r.stderr or r.stdout)


def install_remotion() -> None:
    if sys.platform != "darwin":
        print("跳过 Remotion 预热：苍述 3:4 动效当前以 macOS 为准。")
        return
    REMOTION_PREWARM.mkdir(parents=True, exist_ok=True)
    shutil.copy2(MOTION / "assets" / "remotion-template" / "package.json", REMOTION_PREWARM / "package.json")
    r = run(["npm", "install", "--prefix", REMOTION_PREWARM, "--no-audit", "--no-fund"])
    if r.returncode != 0:
        raise RuntimeError(r.stderr or r.stdout)


def install_model() -> None:
    if not PYTHON.exists():
        raise RuntimeError("Python 环境尚未安装。")
    code = f"""
import tempfile, wave
from pathlib import Path
import mlx_whisper
p = Path(tempfile.gettempdir()) / 'makemoneybuddy-silence.wav'
with wave.open(str(p), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
    w.writeframes(b'\\x00\\x00' * 16000)
mlx_whisper.transcribe(str(p), path_or_hf_repo={MODEL!r}, language='zh')
"""
    r = run([PYTHON, "-c", code], timeout=3600)
    if r.returncode != 0:
        raise RuntimeError(r.stderr or r.stdout)


def install_sfx() -> None:
    if not PYTHON.exists():
        raise RuntimeError("Python 环境尚未安装。")
    r = run([PYTHON, MOTION / "scripts" / "fetch_sfx_library.py", SFX], timeout=1800)
    if r.returncode != 0:
        raise RuntimeError(r.stderr or r.stdout)


def install(args: argparse.Namespace) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    mac_complete = full_mac()
    STEPS = [
        ("Python runtime", install_python, mac_complete),
        ("OpenFilm + Chromium", install_openfilm, True),
        ("Remotion cache", install_remotion, mac_complete and (args.with_remotion or args.all)),
        ("Whisper model", install_model, mac_complete and (args.with_model or args.all)),
        ("SFX library", install_sfx, mac_complete and (args.with_sfx or args.all)),
    ]
    STATE.write_text(json.dumps({"openfilm_version": OPENFILM_VERSION, "status": "installing"}, indent=2))
    failures = []
    for name, fn, enabled in STEPS:
        if not enabled:
            continue
        print(f"== {name}")
        try:
            fn()
            print("   ok")
        except Exception as exc:
            failures.append({"step": name, "error": str(exc)})
            print(f"   failed: {exc}")
    state = {"openfilm_version": OPENFILM_VERSION, "status": "failed" if failures else "ready", "failures": failures}
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2))
    if failures:
        raise SystemExit(json.dumps(state, ensure_ascii=False, indent=2))


def install_skill() -> None:
    target = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "skills" / "makemoneybuddy-video-editor"
    target = target.expanduser().resolve()
    if target == SKILL.resolve():
        print(f"skill 已在目标目录：{target}")
        return
    excluded = {".DS_Store", "__pycache__", ".pytest_cache", ".git"}

    def ignore(_dir: str, names: list[str]) -> set[str]:
        return {name for name in names if name in excluded or name.endswith(".pyc")}

    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SKILL, target, dirs_exist_ok=True, ignore=ignore)
    print(f"skill 已安装：{target}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--install-skill", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--with-model", action="store_true")
    parser.add_argument("--with-sfx", action="store_true")
    parser.add_argument("--with-remotion", action="store_true")
    args = parser.parse_args()
    if not args.check and not args.install and not args.install_skill and not args.all:
        args.check = True
    try:
        if args.install_skill:
            install_skill()
        if args.install or args.all:
            install(args)
        data = check()
        if args.json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print(json.dumps(data, ensure_ascii=False, indent=2))
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)


if __name__ == "__main__":
    main()
