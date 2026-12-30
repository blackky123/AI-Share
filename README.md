# ai-share · 我的 AI skill 共享库

这里放我自己每天在用、并且验证过的 AI skill 与配套脚本。不搞清单式的收藏，只放真的在跑的东西。**一个 skill 一个文件夹**，以后陆续往里加。

## 目录

| 条目 | 干什么用 | 位置 |
|---|---|---|
| storage-analyzer | 只读扫描整机磁盘占用，把每一项分成"可自动清理／需人工判断／谨慎清理"三档，生成交互式 HTML 报告 | [`skills/storage-analyzer/`](skills/storage-analyzer/) |
| devil-advocate-reviewer（杠精评审官） | 把 AI 从"讨好型助手"切成"对抗型评审"：每条批评要写成最强版本、要能在一周内验证、最后给四档裁决。我自己用它审自己的方案，八份报告没一次放我过 | [`skills/devil-advocate-reviewer/`](skills/devil-advocate-reviewer/) |
| ai-year-review（AI 年度使用盘点） | 把多个 AI 客户端与 Agent 的会话记录汇总成一份离线年度盘点看板：总览、平台拆解、活跃趋势、作息热力、工具与精力、全量提问检索。带 SOP、提示词、纸质年鉴模板和 6 个本机平台适配器 | [`skills/ai-year-review/`](skills/ai-year-review/) |
| brainstorming-workshop（多角色头脑风暴工作坊） | 让几个 AI 角色先各自独立想、再合起来评：动态选角色、隔离发散、去重融合、主会话收拢，高分创意必须落到一个最小验证动作 | [`skills/brainstorming-workshop/`](skills/brainstorming-workshop/) |

## 怎么用（三步，两个条目通用）

1. 把 `skills/<条目名>/` 整个目录放进你的技能目录。WorkBuddy 在 macOS 是 `~/.workbuddy/skills/`，其他 Agent 客户端放它读 skills 的那个位置。
2. 重启客户端，加载它：清理那条说的是**加载 storage-analyzer skill，帮我全面盘点一下本机**；杠精那条是**加载杠精评审 skill**，然后接一句**评一下你上一条刚给我的那个方案**；头脑风暴那条是**加载 brainstorming-workshop skill，帮我把这个项目初期想法发散一遍**。
3. 看产物。清理那条先看三档分级，绿色那档可以整批放行，黄色那档一项一项问，红色那档别让它碰；杠精那条先看一句话结论与裁决档位，再逐条看你愿不愿意做它给的验证动作；头脑风暴那条先看想法池和交叉洞察，再看候选方案与优先验证项。

## 用 storage-analyzer 之前，五条我建议你先看

第一个条目是磁盘清理与存储分析。它解决的是我最具体的一个麻烦：一台 2018 年的 256 GB MacBook Pro，加上半年里 AI 让产出成倍增长，我清电脑的频率从一两个月一次，变成了不到一个月一次。

1. **磁盘已经见底的时候，让 AI 直接删，别丢废纸篓。** macOS 删文件默认进废纸篓，那一刻空间并没有回来，越满的时候这个动作越危险。
2. **别信逻辑体积，删一项量一项。** 我遇到过 38.12 GiB 的"Chrome 签名副本"，删掉两份实测回来 0 MB，因为那些副本和应用本体共享 APFS 物理块，是幻影体积。
3. **先只读，再点头。** 扫描这一步是硬只读的（`df`、`du`、`stat`、`ls` 这类），报告里的清理命令默认也只列给你看。但要注意：**完整版带一个本地服务模式（`server.py`），网页报告里绿色那档会出现"移到废纸篓"和"直接删除"按钮，点了是真删**，只靠白名单、路径校验和二次确认兜着。别把它当纯报告用。
4. **别让它碰记忆库、项目仓，以及任何还在被进程引用的东西。** 有一份"看着是残留"的副本，其实被一个跑了一天多的无头浏览器引用着，删它等于把正在跑的东西从底下抽掉。
5. **报告里它自己会写明哪些没验过。** 比如没做真机截图自检、释放量给的是区间。未知标未知的东西，才敢用。

## 用 ai-year-review 之前，三句话

1. **先下载，再把仓库丢给你的 AI。** 把 `skills/ai-year-review/prompts/04_通用_给任何人.txt` 整段贴进去，补一句“先读 README.md 和 SOP.md”，它会带你从盘点数据源开始做。
2. **只读、不上传。** 原始会话里有客户名和项目细节，采集在本机完成；公开仓库只放模板、脚本和提示词，不放任何人的 `data/`。
3. **先跑通一个平台，再加第二个。** 仓库自带 6 个本机适配器；DeepSeek、豆包账号走登录态导出，方法在原话提示词和 SOP 第 1 节。

## 出处与许可

- `storage-analyzer` 的原始作者是 **数字生命卡兹克**，上游仓库 [KKKKhazix/khazix-skills](https://github.com/KKKKhazix/khazix-skills)，MIT 许可，README 里写明可自由使用、修改、再分发。
- 本目录内附上游 MIT 许可原文 [`skills/storage-analyzer/LICENSE`](skills/storage-analyzer/LICENSE)，版权归数字生命卡兹克。
- 本包收录的是**上游完整版**：`SKILL.md`、`scripts/scan.py`、`scripts/server.py`（网页里一键删除）、`scripts/build_report.py`、`assets/report_template.html`、双平台 `references/`。
- 顺带一个提醒：号主本机原先装的那份是**精简版**（`SKILL.md` 只有 2,412 字节，上游完整版 11,410），缺 `server.py` 与报告模板，跑起来才发现功能不全。装完先 `wc -c` 比字节数，别信文件名。
- 号主在 macOS 上自己跑通的三份也一并放在里面：`scripts/scan_mac.py`、`scripts/build_report_mac.py`、`references/macos-号主实测.md`（六条只读命令与五个真实坑）。
- `devil-advocate-reviewer` 是我自建的，**MIT 许可**，见 [`skills/devil-advocate-reviewer/LICENSE`](skills/devil-advocate-reviewer/LICENSE)。机制上借鉴了四个外部开源的同类提示词与我自家另外四个 skill 的做法，逐条署名写在该条目 `SKILL.md` 末行。
- `brainstorming-workshop` 是我自建的，**MIT 许可**，见 [`skills/brainstorming-workshop/LICENSE`](skills/brainstorming-workshop/LICENSE)。方法依据（The Virtual Roundtable、Maestro、ThinkTank 等论文）逐条写在该条目 `references/research-notes.md`，只作设计启发，不作效果证据。
- 各条目如另有许可，以条目目录内的 `LICENSE` 为准。

## 有问题

公众号留言：**小黑斯基**。看到都会回。
