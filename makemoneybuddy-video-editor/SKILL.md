---
name: makemoneybuddy-video-editor
description: 对话式视频剪辑入口。用户要剪口播、去口误/重复/停顿、精简、做字幕或竖屏成片，或者要做动效、motion、图形、数据卡、B-roll、动态片头和可编辑视频工程时使用。入口负责最多五问澄清、选择制作引擎、安装检查和交付，用户不需要知道上游项目名。
---

# MakeMoneybuddy 视频剪辑入口

让用户只说想要的结果，不要求用户选工具。你负责把“剪口播、去重复、做字幕”关联到口播精剪，把“动效、motion、图形、B-roll”关联到 OpenFilm，并在组合任务里按阶段交接。

本 skill 根目录记为 `$SKILL`：

```text
$SKILL/vendor/skills/cangshu-koubo-wudongxiao  # 口播精剪
$SKILL/vendor/skills/cangshu-koubo-motion-edit # 苍述 3:4 动效，高级路线
```

## 先理解，不先问工具

1. 先看用户给了什么：原片路径、口播稿、SRT、品牌素材、参考片、已有工程。能用 `ffprobe`、文件内容或项目目录确认的事实自己查，不问用户。
2. 用 `python3 "$SKILL/scripts/route_intent.py" "<用户原话>"` 做一次初判，再按 [references/routing.md](references/routing.md) 校正。脚本只是防漏，不是最终判断。
3. 只在决定路线或成片方向的信息缺失时提问，按 [references/intake.md](references/intake.md) 的五问漏斗；所有问题加总最多五个。一次只列出当前已经能问的问题，每题给推荐答案。用户说“按推荐”就采用推荐值继续。
4. 在工程目录写 `.video/brief.json`，记录目标、素材、限制、选择、默认值和待确认项。不要把聊天记录整段复制进去。

普通请求不要把“苍述”或“OpenFilm”当作选项丢给用户。用“口播精剪”“动效成片”“可编辑工程”这类用户能理解的词。

## 路由

默认关系：

| 用户意图 | 阶段 | 引擎 |
|---|---|---|
| 剪口播、去口误、去重复、去停顿、精简、做普通字幕、出干净竖屏版 | 口播精剪 | 苍述基座 |
| 动效、motion、动画、数据卡、运动文字、B-roll、动态片头、可编辑 Studio 工程 | 动效设计 | OpenFilm |
| 先剪干净再加动效 | 口播精剪 → 动效设计 | 苍述基座先生成干净母版，OpenFilm 独占最终时间线 |

苍述 3:4 动效版是高级路线，只在用户明确要求它的真人/图形交替视觉体系，或项目已经基于该模板时使用。不要因为用户只说“加动效”就进入它。

组合任务采用单向交接：苍述只产出干净母版、时间信息和字幕；OpenFilm 负责最终字幕、图形、声音和导出。苍述不回写 OpenFilm 的工程。详细边界和例子见 [references/routing.md](references/routing.md)。

## 环境检查

开始实际剪辑前按 [INSTALL.md](INSTALL.md) 运行唯一的检查：

```bash
python3 "$SKILL/scripts/setup.py" --check --json
```

`INSTALL.md` 是唯一的安装说明，其他文档只说明能力边界，不复制安装流程。把检查结果里的 `ready_for` 和 `missing` 对照当前路线。完整口播能力当前以 macOS Apple Silicon 为准；Windows 先走 OpenFilm 动效，自动口播清理的兼容适配另见 [references/platforms.md](references/platforms.md)。

执行苍述脚本时使用检查结果里的 `python`，并设置它返回的环境变量：

```bash
export KOUBO_BASE_SK="<env.KOUBO_BASE_SK>"
export KOUBO_REMOTION_CACHE="<env.KOUBO_REMOTION_CACHE>"
export KOUBO_SFX_LIB="<env.KOUBO_SFX_LIB>"
```

缺少依赖时：

- 只说明这次缺少什么、预计下载量和会受影响的许可。
- 把模型、音效库、Remotion 依赖和 OpenFilm 浏览器合并成一次安装确认，不反复问。
- 用户同意后按 `INSTALL.md` 运行一次安装入口：

```bash
python3 "$SKILL/scripts/setup.py" --install-skill --install --all
python3 "$SKILL/scripts/setup.py" --check --json
```

安装器把运行时放在用户缓存目录，不把模型、Chromium 或 `node_modules` 塞回可分发包。不要在没有用户同意时下载大模型或音效库。

## 执行

### 口播精剪

先完整读 `$SKILL/vendor/skills/cangshu-koubo-wudongxiao/SKILL.md` 以及本次步骤引用的 references，再按其流程执行。使用环境检查返回的 `python`，不要把依赖装进系统 Python。

用户只说“去重复、剪口误、精简、做字幕、出竖屏版”时，这就是主路线。默认不变速；消音、片头防抖等上游要求先问的项目仍按上游规则处理。

### OpenFilm 动效

先运行固定版本的 OpenFilm 手册并完整阅读本次需要的 skill：

```bash
python3 "$SKILL/scripts/run_openfilm.py"
python3 "$SKILL/scripts/run_openfilm.py" skill film
python3 "$SKILL/scripts/run_openfilm.py" skill media
```

需要画布、故事板或镜头布局时再读 `canvas`。创建工程后按手册打开 Studio，让用户能实时看到修改。只读当前 `film.html` 的现状再改，保留 Studio 的锁轨、隐藏轨、覆盖项和版本历史。

### 先精剪再加动效

1. 按苍述基座流程完成转写、剪口误/重复/停顿、字幕与剪点校正，产出工程中的干净母版 `cut.mp4`。
2. 在 OpenFilm 新建工程，把干净母版复制或硬链接进 `assets/`；不要拿已经烤入 9:16 版式和字幕的最终 MP4 继续叠加。
3. 需要沿用已校对的字时，运行：

```bash
python3 "$SKILL/scripts/captions_json_to_vtt.py" <基座工程>/captions.json -o <film工程>/assets/<母版名>.vtt
```

4. 之后只由 OpenFilm 拥有最终时间线、图形、声音和导出。若用户后来要改口误，回到基座母版阶段重做，再作为新版本交给 OpenFilm。

完整阶段边界见 [references/pipelines.md](references/pipelines.md)。

### 苍述 3:4 动效

只有明确命中高级路线时才进入。先完整读 `$SKILL/vendor/skills/cangshu-koubo-motion-edit/SKILL.md`，它的基座规则仍以同目录的 `cangshu-koubo-wudongxiao` 为准。不要在这里复制或改写上游的剪辑、字幕、音效和版式规则。

## 交付

交付前必须真的看过预览或质检产物。给用户：

- 成片或可编辑工程的实际路径。
- 这一版做了什么、哪些是默认选择、哪些是用户指定的。
- 事实来源和授权边界；没有来源的数据不补。
- 质检结论。上游规定必须看的拼图、口型、响度、屏幕文字和可编辑工程预览不能只靠命令退出码代替。

不要为了“看起来完成”而隐瞒降级路径。Mac 完整能力、Windows OpenFilm 路径和尚未实现的 Windows 自动精剪要分别说清楚。

## 打包

生成可发送的单文件包：

```bash
python3 "$SKILL/scripts/package_skill.py"
```

安装包包含入口、固定版本的上游源码、安装器、路由和许可；运行时缓存不进入包。
