#!/usr/bin/env bash
set -euo pipefail

REPO_SLUG="${MAKEMONEYBUDDY_REPO:-GodblessJack/makemoneybuddy-video-editor}"
BRANCH="${MAKEMONEYBUDDY_BRANCH:-main}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

say() { printf '%s\n' "$*"; }
fail() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
need() { command -v "$1" >/dev/null 2>&1 || fail "缺少 $1"; }

need curl
need tar
need python3

if [ "$(uname -s)" != "Darwin" ]; then
  fail "这个安装入口用于 macOS Apple Silicon；Windows/Linux 的 OpenFilm-only 安装另见仓库说明。"
fi

if ! command -v uv >/dev/null 2>&1; then
  say "安装 uv..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  command -v brew >/dev/null 2>&1 || fail "缺少 ffmpeg/ffprobe，且没有 Homebrew。先安装 Homebrew 或 ffmpeg。"
  HOMEBREW_NO_AUTO_UPDATE=1 brew install ffmpeg
fi

if ! command -v node >/dev/null 2>&1 || ! command -v npm >/dev/null 2>&1; then
  command -v brew >/dev/null 2>&1 || fail "缺少 Node.js/npm，且没有 Homebrew。先安装 Node.js 22+。"
  HOMEBREW_NO_AUTO_UPDATE=1 brew install node
fi

if ! xcode-select -p >/dev/null 2>&1; then
  say "需要 Xcode Command Line Tools。正在打开安装器；完成后重新运行本命令。"
  xcode-select --install || true
  exit 2
fi

say "下载 MakeMoneybuddy video-editor..."
curl -fsSL "https://github.com/${REPO_SLUG}/archive/refs/heads/${BRANCH}.tar.gz" |
  tar -xz -C "$TMP"

ROOT="$(find "$TMP" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
[ -n "$ROOT" ] || fail "下载包解压失败"

say "安装 skill 和运行时..."
python3 "$ROOT/makemoneybuddy-video-editor/scripts/setup.py" --install-skill --install --all

say "最终检查..."
CHECK_JSON="$(python3 "$HOME/.codex/skills/makemoneybuddy-video-editor/scripts/setup.py" --check --json)"
printf '%s\n' "$CHECK_JSON"
python3 -c '
import json, sys
d = json.loads(sys.argv[1])
if d["full_mac"] and not d["ready_full_mac"]:
    raise SystemExit("安装完成但完整检查未通过：" + ", ".join(x["component"] for x in d["missing"]))
if "motion" not in d["ready_for"]:
    raise SystemExit("OpenFilm 动效检查未通过")
' "$CHECK_JSON"

say ""
say "安装完成。在 Codex 中调用 \$makemoneybuddy-video-editor。"
