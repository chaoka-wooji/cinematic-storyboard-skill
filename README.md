# Cinematic Storyboard Skill

**Storyboard Director v2.1** · 从一句创意到一份能检查时长、逐镜修改、离线预演的分镜方案。

[使用入口](SKILL.md) · [12 秒品牌片](examples/pulse/README.md) · [8 秒竖屏循环](examples/loop/board.json) · [数据格式](schemas/board.md) · [MIT](LICENSE)

## v2.1 · 用两场戏试一次改镜

> 为一部 60 分钟的电影做分镜。按场设置节奏，检查角色知道了什么、道具到了谁手里，以及前面埋的线索在哪里得到回应。给可跳转的文字预演，保留有表演价值的长镜。无需出图。

[《替班》样例](examples/key/board.json) 用四镜演示这套检查。S02 的钥匙交到小岑手中，S03 清晨她独自来到店门前。把 S03 的 expect 改为“师傅手里”，检查器会指出入镜状态冲突。还原后可在预演中试以下操作。

- 筛选“节奏待看”，查看 S02 第 4 秒的候选切点。S03 保留回望空巷的等待。
- 展开“伏笔与回收”，从空钩跳到开门，核对问题与答案。
- 展开“跨场状态”，沿钥匙转手和小岑的认知变化回看原镜。
- 按场跳转、搜索对白、倍速播放、导出审阅标记。无需图片或联网服务。

详见 [字段和复核规则](schemas/continuity.md)。

## 先试一个镜头

> 使用 storyboard-director 做一条 12 秒的品牌 MG。让一颗蓝点的一次撞击引发十二颗点的接力，最后成为字标的句点。16:9，无旁白。给完整制作包、可续作 JSON 和离线预演。

| 时码 | 画面与声音 | 为什么在这里切 |
|---|---|---|
| 0–2.4s | 蓝点悬停、落下、压扁 | 在最大压缩时交接，让敲击声延续到下一镜 |
| 2.4–3.9s | 反弹并扩散成圆环 | 位置不变，径向运动转成顺时针接力 |
| 3.9–8.2s | 十二声木音逐点传递，只留顶部一点 | 停顿后重复开场动作 |
| 8.2–12s | 蓝点落成句点，字标显现 | 留 2.3 秒读完整字标 |

[查看四镜的关键帧与视频指令](examples/pulse/board.json)。可继续输入「只改 S03，节奏更紧，保留切入切出位置与总长」。沿用镜号，检查两侧交接，另存修订版。

## 安装

将整个仓库放到工具可发现的技能目录，文件夹名用 `storyboard-director`。例如在支持项目级 `.agents/skills` 的环境中，从项目根目录运行以下命令。

```sh
git clone https://github.com/chaoka-wooji/cinematic-storyboard-skill.git .agents/skills/storyboard-director
```

其他目录可按宿主配置替换，例如 `~/.claude/skills/storyboard-director` 或 `~/.qoder/skills/storyboard-director`。已克隆的用户先保留本地更改，在仓库中运行 `git pull --ff-only`。手动下载请保留相对目录，只复制 SKILL.md 会丢失模块、模板和脚本。

## 选择交付范围

| 需要什么 | 怎样提问 |
|---|---|
| A 快速生成 | “直接做 30 秒剧情分镜，包含声音和剪辑点。” 默认按要求交付，完整制作包才需要所有模块 |
| B 分步确认 | “每一步等我确认，先做简报。” |
| C 创意探索 | “先给三个不同方向，暂不拆镜。” |
| D 局部执行 | “沿用这份分镜，仅补第 5–8 镜的视频指令。” |

[九步流程](SKILL.md) 从简报、创意、叙事、美术、场面节奏进入镜头、连续性、关键帧和视频指令。支持 [7 种类型及混合模式](modes/profiles.md)。按需读取叙事、摄影、艺术、剪辑、动效与声音六类参考，含 [25 种视觉预设](knowledge/art.md)。[生成适配](adapters/generation.md) 分离画面描述、平台参数和后期任务。制作指令可交给其他工具，仓库本身不调用付费生成接口。

## 本地检查与预演

以仓库根目录为工作目录，使用 Python 3.9+ 标准库。下列命令将覆盖同名导出文件。

```sh
mkdir -p outputs
python3 scripts/board.py examples/key/board.json --html outputs/key.html --report outputs/key-review.json
python3 scripts/board.py examples/pulse/board.json --html outputs/pulse.html --csv outputs/pulse.csv
python3 scripts/board.py examples/loop/board.json --html outputs/loop.html
python3 -m unittest discover -s tests -v
```

打开导出的 HTML 即可播放。进度条按成片时间定位，支持跳镜、首尾帧查看、提示词复制、明暗切换和审阅状态导出。没有图片时展示动作文字。可选择镜号命名的本地 PNG、JPEG 或 WebP 关键帧，如 `S01.png` 与 `S01-end.png`。在页面选择的图片仅供本次查看。显式追加 `--frames 本地目录` 可把已有图片嵌入 HTML。用导出的审阅 JSON 重新生成页面即可恢复标记。预演为无声静帧序列，声音以时间提示呈现。

检查脚本会拒绝重复镜号、空隙或重叠、时长错误、无效引用、缺失交接和全量包缺失的提示词。它无法判断实际画面的运动、表演和节奏是否自然。剪辑前请复核关键帧与实际音轨。

## 从 v1.4 迁移

旧模块一至六依次对应 M03、M05、M06、M04、M08、M09。美术提前到分镜前，新加 M01 简报、M02 创意和 M07 连续性。旧路径保留历史规则，运行时以 [SKILL.md](SKILL.md) 的 v2 导航为准。[网球女孩](examples/tennis-girl/README.md) 保留旧编号，58 镜共 180 秒，提示词为 16 镜图像与 11 镜视频节选。

## 贡献

公开示例请使用可分享的原创或获授权素材。私人项目放在本地 projects 目录，导出放在 outputs 目录。提交前检查暂存文件和差异，忽略规则无法保护已追踪文件或识别写在正文里的密钥。
