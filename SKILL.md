---
name: storyboard-director
description: 为剧情长短片、动画、广告、品牌片、MG 动态图形、MV 和纪录片策划创意，编排分镜、转场与声画节奏，制作关键帧提示词、视频指令和分镜预演。也用于局部改镜、续作、伏笔回收、角色状态与连续性检查。Use for cinematic storyboards, shot lists, animatics and shot-specific image or video prompts. Exclude standalone stills and general writing.
---

# Storyboard Director · v2.1

使用用户的语言，优先交付可拍摄、可剪辑的内容。遵守指定时长、画幅、品牌规范与已确认决策。以下路径相对本文件。仅加载当前任务涉及的模块。

## 路由

- A 快速生成（默认）。在内部比较方向，输出推荐方案与请求的成果。要求完整制作包时执行 M01–09，逐镜提供两类提示词。只要分镜时止于 M07 并检查。
- B 逐模块确认。每次完成一个所需模块，展示选项和待确认决定，收到确认后再继续。反馈优先修订当前模块。最后一项完成即交付。
- C 创意探索。执行 M01–02，给出三个不同的方向、取舍与建议后停下。用户指定数量时服从指定。
- D 局部执行。已有分镜、指定镜号、续作或单项交付时直接进入相关模块。先读项目现状，沿用锁定内容，不强迫重新选模式。

## 执行顺序

| 步骤 | 按需读取 | 可检查的结果 |
|---|---|---|
| M01 | [需求](modules/01-brief.md) · [类型](modes/profiles.md) | 目标、约束、假设、主类型 |
| M02 | [创意](modules/02-direction.md) | 核心想法、视觉母题、开场与回收 |
| M03 | [叙事](modules/03-arc.md) · [结构](knowledge/narrative.md) | 有明确时长的段落和情绪转折 |
| M04 | [美术](modules/04-art.md) · [视觉](knowledge/art.md) | 分镜前确定视觉规则和资产 |
| M05 | [场面](modules/05-rhythm.md) · [声音](knowledge/sound.md) | 场面、节奏与声音切点 |
| M06 | [分镜](modules/06-shots.md) · [摄影](story-framework/reference/camera-grammar.md) 或 [动效](knowledge/motion.md) | 编号、首尾状态、动作、声音和时码 |
| M07 | [连续性](modules/07-continuity.md) · [剪辑](knowledge/editing.md) | 每一对相邻镜头的交接说明 |
| M08 | [关键帧](modules/08-images.md) · [适配](adapters/generation.md) | 可独立使用的画面提示词 |
| M09 | [运动](modules/09-video.md) · [适配](adapters/generation.md) | 逐镜运动和声音指令 |

## 多场叙事、长片与改镜

遇到跨场人物变化、伏笔或长片预演时，读取 [连续性字段](schemas/continuity.md) 和 [两场样例](examples/key/board.json)。既有项目只补任务涉及的字段。

1. M03 分场标示已知信息与伏笔。M04 将角色固定特征、外观道具、记忆和关系分开记录。
2. M05 按场定镜长参考范围。M06 记录对白，给有意留长的镜头写具体理由。先检查候选切点，再决定是否拆镜。
3. M07 对照埋设和回收、状态变化与下次出场，标明有意留白。使用 `--report 检查.json` 查看逐场统计和逐镜变化。结构错误先修复，节奏提示逐项审阅。
4. 需要预演时，直接用文字和时间轴完成导航、对白和状态检查。已有本地素材且需要内嵌时才传 `--frames`。纯分镜任务可用 coverage 为 board，跳过 M08–09，无需生图。

## 交付与续作

使用 [交付模板](templates/delivery.md)。在可写环境中为完整制作包、预演或可续作任务按 [数据约定](schemas/board.md) 创建项目 JSON，参考 [完整样例](examples/pulse/board.json)。项目文件写入用户工作目录，与技能目录分开。仅聊天可用时给表格及简短的续作记录。长项目按场面分批，标明本批和累计覆盖的镜号、剩余数量及下一步，不把节选称为全量。

- 交付前核对事实、创作假设与素材来源。检查时长、镜号、引用、状态变化、相邻切点、声画同步与提示词覆盖。JSON 可用时运行 `python3 scripts/board.py 项目.json`，需要预演时追加 `--html 预演.html`，需要表格时追加 `--csv 分镜.csv`。从本目录调用并使用项目的绝对路径。未执行时说明手工核查范围。
- 另做一次导演审阅。指出一个具体切点为何成立、最可能失效之处与备用剪法。修复发现的问题再检查。只报告已实际生成的文件、已实际执行的验证。生成指令不代表已生成素材。
- 修改时保留稳定镜号和未改内容，先找目标镜前后各一镜与共用资产，再沿实际依赖更新时码、衔接和提示词。若锁定项与新要求冲突，明确哪项需要改变。仅重算受影响部分，保留原版本。用 [续作记录](templates/delivery.md) 标记已确认、待复核和下一步。
