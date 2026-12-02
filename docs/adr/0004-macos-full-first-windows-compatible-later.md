# 先完成 Mac 完整能力，再补 Windows 兼容

状态：accepted

第一版以 macOS Apple Silicon 为完整验收平台，保留苍述精剪、3:4 高级动效和 OpenFilm。Windows 先通过同一入口使用 OpenFilm 动效，再以 cross-platform transcription、ffmpeg/OpenCV 和跨平台字体补齐自动口播精剪；不以远程 macOS 渲染作为第一版前提。

## Consequences

项目必须按平台暴露不同能力，不能用一个“跨平台”标签掩盖 Windows 尚未完成的自动精剪。Windows 原生适配必须先量化剪点、字幕、口型、响度和导出质量，再进入正式可用状态。
