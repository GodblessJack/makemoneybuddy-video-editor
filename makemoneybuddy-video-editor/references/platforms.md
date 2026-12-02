# 平台范围

## macOS Apple Silicon：完整能力

支持：

- 苍述口播精剪
- 苍述 3:4 高级动效
- OpenFilm 自定义动效和 Studio

依赖：

- `ffmpeg`、`ffprobe`
- `uv`、Python 3.12 虚拟环境
- `mlx-whisper` 和 Whisper 模型
- Node.js、`npm`
- Xcode Command Line Tools 中的 `swiftc`
- 固定版本 OpenFilm 和 Chromium

## Windows：先兼顾，再逐步补齐

第一版安装器仍可在 Windows 安装 OpenFilm，并用它完成动效、时间线和可编辑工程。苍述自动口播精剪暂不宣传为可用，因为原版依赖 MLX 和 macOS Vision。

后续原生兼容路线：

1. 把转写适配到 `faster-whisper`。
2. 复用 ffmpeg/OpenCV 剪口误、重复、停顿和字幕逻辑。
3. 用可授权的跨平台字体替换 macOS 系统字体。
4. 动效继续优先走 OpenFilm，不先移植 Vision 抠像和 Remotion 模板。
5. 在 Windows 实机完成剪点、口型、字幕和导出验收后才标记为可用。

精确同质方案是远程 macOS 渲染，但需要额外的服务、存储和隐私边界，不作为第一版前提。

## Linux

只保证 OpenFilm 动效路径。苍述完整口播和 3:4 高级动效不承诺可用。
