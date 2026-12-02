# MakeMoneybuddy Video Editor

一个面向 Codex / Claude 的视频剪辑入口：用户只说想做什么，技能自动判断是口播精剪、OpenFilm 动效，还是“先精剪再动效”的组合流程。

## 它能做什么

- **口播精剪**：去掉口误、重复、长停顿，做字幕和竖屏成片。
- **动效成片**：用 OpenFilm 做图形、运动文字、数据卡、B-roll 和可编辑时间线。
- **组合流程**：先由口播引擎生成干净母版，再交给 OpenFilm 完成最终动效。
- **五问澄清**：不需要知道底层使用了什么工具；问题总数最多五个，已经能从素材判断的项不会重复问。
- **优先复用环境**：已有可用的 OpenFilm 会直接复用，不强制重复安装。

完整口播能力目前以 macOS Apple Silicon 为准。Windows 先提供 OpenFilm 动效链，自动口播精剪将在原生兼容验证通过后开放。

## 一键安装

macOS Apple Silicon（完整口播链路）：

```bash
curl -fsSL https://raw.githubusercontent.com/GodblessJack/makemoneybuddy-video-editor/main/install.sh | bash
```

安装器会下载本仓库、安装 `$makemoneybuddy-video-editor`、复用或补齐 OpenFilm，并把大模型、Chromium、Python/Node 依赖、Remotion 缓存和音效库放到用户缓存目录。依赖不会打包进 skill zip。

## 交给 Codex / Claude 的一句话

```text
请完整安装 https://github.com/GodblessJack/makemoneybuddy-video-editor 里的 $makemoneybuddy-video-editor：优先复用本机已有 OpenFilm，补齐 macOS 所需依赖，运行官方检查直到 clean_cut、motion、cangshu_motion 全部 ready，并用一个最小测试视频验证转写、精剪、动效工程和导出链路。
```

## 手动检查

```bash
python3 ~/.codex/skills/makemoneybuddy-video-editor/scripts/setup.py --check --json
```

## 项目结构

```text
makemoneybuddy-video-editor/  # 可安装 skill
install.sh                    # 一键下载、安装、检查
docs/                         # 设计与 ADR
THIRD_PARTY_NOTICES.md        # 第三方许可以及边界
```

## License

本项目自身使用 MIT。内置的 `cangshu-koubo-video-skills` 仍为 Apache-2.0；OpenFilm 等运行时依赖保留各自许可。详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
