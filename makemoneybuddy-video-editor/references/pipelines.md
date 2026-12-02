# 制作链路

## 口播精剪

以 vendored 的 `cangshu-koubo-wudongxiao/SKILL.md` 为唯一流程源。入口只负责前置澄清、环境选择和交付检查。

正常产物是 9:16 精剪成片。不要把这条路的字幕、版式和呼吸动效规则复制到 OpenFilm。

## OpenFilm 动效

以固定版本的 OpenFilm 手册、`film` 和按需的 `media`/`canvas` skill 为唯一流程源。入口负责：

- 把用户素材复制或硬链接进工程。
- 让 Studio 的时间线和可编辑工程保持权威。
- 在修改 `film.html` 前重新读取当前内容，尊重锁轨、隐藏轨、覆盖项和版本历史。

## 两段式交接

适用：用户既要自动精剪口播，又要自定义动效。

### 第一段：干净母版

按苍述基座完成：

1. 整理 `source.mov`。
2. 转写、剪口误/重复、剪长停顿、校正剪点。
3. 对字幕并输出 `cut.mp4`、`cut_transcript.json`、`captions.json`。

在这里停止，不继续渲染 9:16 版式。将 `cut.mp4` 作为后续动效的母版。

### 第二段：最终动效

1. 创建 OpenFilm 工程。
2. 把 `cut.mp4` 复制或硬链接到 `assets/`。
3. 如需沿用已校对字幕，把 `captions.json` 转成同名 `.vtt` 放在视频旁边。
4. 所有图形、B-roll、BGM、音效、字幕位置和最终导出只在 OpenFilm 工程里完成。

### 变更规则

- 改口误和剪点：回第一段生成新母版，再作为新素材交给 OpenFilm。
- 改动效、图形、声音或字幕版式：只改 OpenFilm，不重跑苍述基座。
- 不要试图让苍述 `plan.json` 和 OpenFilm `film.html` 双向同步。

## 苍述 3:4 动效

只在高级路线启用。必须完整读 `cangshu-koubo-motion-edit/SKILL.md`；基座规则仍读同目录的 `cangshu-koubo-wudongxiao/SKILL.md`。它的 Remotion 模板、音效、画风和质检都以 vendored 源码为准。
