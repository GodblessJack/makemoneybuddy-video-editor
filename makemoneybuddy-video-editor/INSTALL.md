# 安装与检查

这是本 skill 唯一的安装指引。依赖不随可分发包携带；运行时会安装到用户缓存目录。

## 一次安装

解压后运行：

```bash
python3 makemoneybuddy-video-editor/scripts/setup.py --install-skill --install --all
```

它会依次：

1. 检查一台电脑是 macOS、Windows 还是 Linux。
2. 把 `makemoneybuddy-video-editor` 安装到 `~/.codex/skills/makemoneybuddy-video-editor`。
3. 安装当前平台可用的运行时。
4. 下载大体积组件到用户缓存目录。
5. 重新检查并输出 `ready_for`。

macOS Apple Silicon 的完整安装包括 Python 3.12、口播依赖、Whisper 模型、OpenFilm 和 Chromium、Remotion 缓存和约 3.3MB 音效库。Windows 第一版只安装 OpenFilm 动效链；自动口播精剪仍以 macOS 为准。

## 以后只检查

```bash
python3 ~/.codex/skills/makemoneybuddy-video-editor/scripts/setup.py --check --json
```

## 缓存与升级

- 运行时默认在：macOS `~/Library/Caches/makemoneybuddy-video-editor`，Windows `%LOCALAPPDATA%\makemoneybuddy-video-editor`，Linux `~/.cache/makemoneybuddy-video-editor`。
- 可用 `MAKEMONEYBUDDY_CACHE` 改缓存目录。
- 已经能运行的 OpenFilm 命令会被优先复用，不会为了统一入口强制再装一套。
- 安装器重复运行会复用已有缓存，只补缺失项。
- 上游源码固定在 `vendor/manifest.json` 中；运行依赖版本由安装器固定。
- 可分发包不包含模型、`node_modules`、Chromium、音效库或用户工程。
