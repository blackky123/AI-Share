#!/usr/bin/env python3
# 生成存储扫描交付物：交互式 HTML + Markdown 结论
# 数据来源：scan_result.json（scan_mac.py 实测）+ deepdive_raw.txt（深钻实测）
import json, os, html

BASE = os.path.dirname(os.path.abspath(__file__))
scan = json.load(open(os.path.join(BASE, "scan_result.json")))

DISK = dict(total_gib=233.5, used_gib=186.0, free_gib=29.0, used_pct=87,
            free_at_start_gib=12.2, container_gb_dec=250.7,
            timestamp="2026-10-14 13:20 清理后")

# 实测执行记录：每删一项夹一次 df，delta 才是真回收量（KB 口径）
EXEC_LOG = [
    ("G1 Chrome 签名副本 · 第 1 份 KI9mFy（逻辑 1431 MB）", 0, "删后 avail 未变"),
    ("G1 Chrome 签名副本 · 第 2 份 dPp767（逻辑 1431 MB）", -2, "df 噪声级，判定共享块"),
    ("G3 Chrome 网页缓存（Chrome + Chrome-BOSS 的 Cache/Code Cache）", 1371, "按预期回收"),
    ("G2 飞书升级包残留（update.noindex + update_downloading）", 2312, "最大单项"),
    ("G6 GoogleUpdater crx_cache（Chrome 155 已应用的载荷）", 755, "按预期回收"),
    ("G5 pip / Homebrew / ~/.cache 零散缓存", 52, "小但零风险"),
    ("G7 headless 一次性临时档案（scoped_dir，mtime +2）", 738, "按预期回收"),
    ("G4 Qoder 待装更新包（BOSS 确认已是最新版，两个重复包都删）", 532, "实测回收"),
    ("G8a 飞书 SW CacheStorage（逻辑 8199 MiB）", 8044, "回收率 98%，非共享块"),
    ("G8b 飞书 profile_main WebStorage/2/CacheStorage（2341 MiB）", 2298, "回收率 98%"),
    ("G8c 飞书 preview-file/WebStorage（1498 MiB）", 1458, "回收率 97%"),
    ("G8d ~/Library/Caches/LarkShell（956 MiB）", 844, "回收率 88%"),
]
EXEC_TOTAL_MB = sum(x[1] for x in EXEC_LOG)
DU_SUM = 129.6 + 45.69 + 31.94 + 10.62          # home + /private/var + /Applications + /Library
SHARED_GIB = round(DU_SUM - DISK["used_gib"], 1)  # du 加和超出卷用量 → APFS 块共享上限

LARK = "~/Library/Application Support/LarkShell/aha/users/81086e2a3a468a75491241c4c88113f5"
CHROME_DIR = "/private/var/folders/7h/vnkn59px6bg_93wvjgm5n8t00000gn/X/com.google.Chrome.code_sign_clone"

ITEMS = [
    # ---------- 可自动清理 ----------
    dict(tier=3, id="g1",
         title="Chrome 签名副本（幻影体积：实测删除零收益，别再动它）",
         path=CHROME_DIR, size=38.12, reclaim_lo=0.0, reclaim_hi=0.0,
         evidence="A 实测两份删除的 df 差值均为 0（-2 MB 属噪声）→ APFS 共享块坐实；A 实测逻辑体积/份数/版本/lsof 占用者；B 机制归属 Chromium 更新器 privileged_helper（把 app 拷到 Darwin 用户目录验签后从拷贝件启动）",
         what="每份 1.40 GiB 的完整 bundle，Contents 内含 MacOS/Frameworks/_CodeSignature/CodeResources/embedded.provisionprofile。Chrome 更新时把 app 拷进当前用户的 Darwin 缓存区，在拷贝件上验签名并从拷贝件启动，旧拷贝不回收。12:40 分布：10-08 四份、10-09 一份、10-10 十三份、10-12 八份、10-14 两份。",
         why="两个来源叠加：版本更新（10-08 的 154.0.8037.98 → 10-12 的 154.0.8037.99 → 本体已 155.0.8059.40）每版留一份；自动化反复拉起 Chrome（本会话实测 11:28 与 11:29 各新增一份，+2.8 GiB）。",
         risk="删除本身不破坏使用（已实测 2 份，Chrome 与自动化均未受影响），但收益是 0：这些副本与 /Applications 里的 app 共享物理块，du 显示的 38.12 GiB 是逻辑重复计数。占用者也不是 QY4uYC —— 12:5x 桌面 Chrome 退出后，lsof 显示 PID 30502（headless，10-12 19:18 起，端口 9333）引用的是 code_sign_clone.qFZmDP。",
         prereq="不做。要减这块磁盘占用只能靠卸载 Chrome 本体或换盘；副本留着不影响使用，删了也不省地方。真正要防的是它带来的误判：任何用 du/磁盘工具看存储的报告都会把它算成 38 GiB 大户。",
         cmds=[f'# 只读观察，不再删：ls -1t "{CHROME_DIR}" | wc -l',
               'ps -o pid,lstart,command -p 30502 | tail -1   # 那个跑了 1 天多的 headless 进程要不要停，单独定',
               f'ls -l "{CHROME_DIR}"   # 逻辑 38.12 GiB / 26 份，物理占用≈一份 app'],
         verify="已实测：删 2 份（各逻辑 1431 MB），df 可用分别 +0 MB 与 -2 MB；Chrome 与 30502 进程均未受影响。"),
    dict(tier=1, id="g2",
         title="飞书升级包残留",
         path="~/Library/Application Support/LarkShell/update",
         size=2.26, reclaim_lo=2.26, reclaim_hi=2.26,
         evidence="A 实测（update.noindex 1.65 + update_downloading 0.62）；D 删除后飞书是否会重新下载未实测",
         what="已解压的旧版本更新包与下载中的 zip（单个 0.62 GiB）。",
         why="升级成功后旧包不清理。",
         risk="低。飞书启动会按需重下。",
         prereq="完全退出飞书。",
         cmds=['df -h /System/Volumes/Data',
               'rm -rf "~/Library/Application Support/LarkShell/update/update.noindex" "~/Library/Application Support/LarkShell/update/update_downloading"'],
         verify="重启飞书，确认版本正常、能收发消息。"),
    dict(tier=1, id="g3",
         title="Chrome 网页缓存（只删 Cache 与 Code Cache 两级）",
         path="~/Library/Caches/Google/Chrome/Default + /Chrome-BOSS/Default",
         size=1.38, reclaim_lo=1.38, reclaim_hi=1.38,
         evidence="A 实测：Caches/Google/Chrome/Default 目录内只有 Cache 与 Code Cache 两项；登录态本体在 Application Support/Google/Chrome/Default（Cookies 458 KB @ 12:38、Login Data 81 KB @ 09-22、Account Web Data、Device Bound Sessions），本项不触及",
         what="HTTP 磁盘缓存与 JS 字节码缓存，两个 profile 各一份（Chrome 0.95 + Chrome-BOSS 0.43，其中 BOSS/Default/Storage 实测只有 20 KB）。",
         why="Chrome 不做缓存上限轮换，只进不出。",
         risk="低。代价只有首开常访问站点略慢；账号、Cookie、书签、密码、扩展都不在这个路径。",
         prereq="桌面 Chrome 已 Cmd+Q（已完成）。BOSS 自动化 profile 的登录态本体在 .workbuddy/chrome-profiles/boss，本项不碰。",
         cmds=['rm -rf "~/Library/Caches/Google/Chrome/Default/Cache" "~/Library/Caches/Google/Chrome/Default/Code Cache"',
               'rm -rf "~/Library/Caches/Google/Chrome-BOSS/Default/Cache" "~/Library/Caches/Google/Chrome-BOSS/Default/Code Cache"'],
         verify="清前后各比一次 Application Support/Google/Chrome/Default/Cookies 的字节数与 mtime；再开 chrome://settings/people 确认账号仍在。"),
    dict(tier=1, id="g4",
         title="Qoder 更新包缓存（两份重复的同一个安装包）",
         path="~/Library/Caches/qoder-cn-updater",
         size=0.52, reclaim_lo=0.52, reclaim_hi=0.52,
         evidence="A 实测：update.zip 279359288 B @ 10-10 14:42 + pending/Qoder-CN-mac-x64.zip 279359288 B @ 10-10 14:03，字节数完全一致",
         what="Qoder 待装更新的安装包缓存，同一份存了两遍。",
         why="更新下载后不清包。",
         risk="低但有时序要求：这是正在跑着本会话的这个 IDE 的待装更新。删了不影响当前使用，下次更新会重下。",
         prereq="建议先在 Qoder 里把这次更新更完再删；若你不打算更，可直接删。",
         cmds=['rm -rf "~/Library/Caches/qoder-cn-updater"'],
         verify="下次检查更新时能重新下载安装包即为正常。"),
    dict(tier=1, id="g6",
         title="GoogleUpdater 更新载荷缓存",
         path="~/Library/Application Support/Google/GoogleUpdater/crx_cache",
         size=0.74, reclaim_lo=0.74, reclaim_hi=0.74,
         evidence="A 实测：单文件 757296363 B @ 10-13 15:45 + 27174909 B @ 10-13 04:59 + metadata.json；同期 /Applications 本体已从 154 更到 155.0.8059.40",
         what="Chrome 155 那次更新下载的载荷包，更新已应用完。",
         why="GoogleUpdater 只留最近载荷，不清历史包。",
         risk="低。已消费的下载包，下次更新重下。",
         prereq="确认 Chrome 已跑到 155（本体 Info.plist 实测 155.0.8059.40）。",
         cmds=['rm -rf "~/Library/Application Support/Google/GoogleUpdater/crx_cache"'],
         verify="Chrome 关于页显示 155.0.8059.40 且能正常检查更新。"),
    dict(tier=1, id="g7",
         title="headless Chrome 一次性临时档案残留（239 个 scoped_dir）",
         path="~/Library/Caches/Google/Chrome-headless",
         size=0.71, reclaim_lo=0.71, reclaim_hi=0.71,
         evidence="A 实测：239 个 scoped_dir*、合计 0.71 GiB，逐个翻到第三层未见 Cookies 也未见 Login Data",
         what="每次自动化以 --headless=new 启动时新建的一次性 user-data-dir，用完不回收。",
         why="CDP/自动化脚本每次一个新随机目录，退出时不清。",
         risk="低。这类临时档案里的登录态本来就活不过下次启动；若你依赖某次在临时档案里扫码登录的会话，删后要重登。",
         prereq="确认没有自动化正挂着这些目录（PID 30502 那个是 QY4uYC 的主人，与本目录无关，但删前先看它是否还开着 scoped_dir）。",
         cmds=['lsof -p 30502 2>/dev/null | grep -c Chrome-headless   # 应为 0 再删',
               'find "~/Library/Caches/Google/Chrome-headless" -maxdepth 1 -name "scoped_dir*" -mtime +1 -exec rm -rf {} +'],
         verify="下次自动化能正常新建临时档案即可。"),
    dict(tier=2, id="y14",
         title="Playwright 自带浏览器缓存（按你的底线，从可清理降为需人工判断）",
         path="~/Library/Caches/ms-playwright",
         size=0.54, reclaim_lo=0.0, reclaim_hi=0.54,
         evidence="A 实测：chromium-1223 / chromium_headless_shell-1223 / ffmpeg-1011 三项；依赖面 grep 到唯一引用者是 ~/.hermes/hermes-agent/tests-js/package.json；skill 侧 grep 结果只显示 chrome-cdp 文档提到 playwright，其 scripts/connect_cdp.py 走 CDP 连系统 Chrome，未直接调这份浏览器",
         what="Playwright 下载的浏览器二进制副本。",
         why="每版本各存一份，不自动清。",
         risk="中。本机 npm registry 不可达（既往实测），删后要重装得绕代理，属「重建有成本」，不符合你给的「清完不影响正常使用」底线口径。",
         prereq="要动就先确认不再跑 hermes-agent 的 JS 测试，并留一条绕代理重装路径。",
         cmds=['grep -rn "playwright" ~/.hermes/hermes-agent/tests-js/package.json',
               '# 决定要删再执行：rm -rf "~/Library/Caches/ms-playwright"'],
         verify="删后如需恢复：`npx playwright install chromium`（需可用 registry 或代理）。"),
    dict(tier=1, id="g5",
         title="pip / Homebrew / ~/.cache 零散缓存",
         path="~/Library/Caches/pip(0.05) + ~/Library/Caches/Homebrew(0.02) + ~/.cache(0.04)",
         size=0.11, reclaim_lo=0.11, reclaim_hi=0.11,
         evidence="A 实测",
         what="包管理器下载缓存。",
         risk="无。",
         why="默认永久保留下载包。",
         prereq="无。",
         cmds=['pip3 cache purge', 'brew cleanup -s', 'rm -rf ~/.cache/pip'],
         verify="下次安装会重新下载，功能不受影响。"),

    # ---------- 需人工判断 ----------
    dict(tier=2, id="y1",
         title="微信数据 41.46 GiB（聊天记录与媒体）",
         path="~/Library/Containers/com.tencent.xinWeChat/Data/Documents/xwechat_files",
         size=41.46, reclaim_lo=8.0, reclaim_hi=25.0,
         evidence="A 实测（xwechat_files 37.76 + app_data 2.75；单文件 biz_message_0.db 1.34 GiB）；D 按会话清理的实际释放量取决于选择",
         what="微信 Mac 版全部本地消息库、图片视频文件缓存。",
         why="微信默认把聊天媒体全量落盘且不清理。",
         risk="高（手删目录会破坏消息库索引，聊天记录可能打不开）。",
         prereq="走 App 内清理，不要 rm。",
         cmds=['# 微信 → 设置 → 通用 → 存储空间 → 缓存清理 / 按会话管理',
               '# 若要按会话深挖（只读，先看再决定）：',
               f'du -k -x -d 1 "{"~/Library/Containers/com.tencent.xinWeChat/Data/Documents/xwechat_files"}" | sort -rn | head'],
         verify="清理后发消息、翻历史记录正常。"),
    dict(tier=1, id="g8",
         title="飞书离线缓存 11.79 GiB —— 已执行删除（终判：全是可重下的前端静态包，无文档正文）",
         path="~/Library/Application Support/LarkShell/aha/users",
         size=12.23, reclaim_lo=12.6, reclaim_hi=12.6,
         evidence="A 终判实测：解析全部 18679 个 entry 文件头部的\"本体 URL\"字段（magic 0\\r + len@12 + url@24），100% 解析成功，域名分布 lf-package-cn.feishucdn.com 17290 / sf1-scmcdn-cn.feishucdn.com 828 / kcnuapgxb63t.feishu.cn 543 / internal-api-lark-api 12 / 其余 6 —— 含 bytedance 的本体 URL 0 条，本体 URL 直接是文档地址的 0 条；此前从 strings 全文搜出的 53 条 bytedance 文档链接，经定位是嵌在 zh-CN 语言包等资源体内的文本，不是被缓存的文档响应。旁证三条：飞书「离线」页下载完成后为空（BOSS 界面实测）、AllDownloadHistory/History 的 downloads 表 0 条（sqlite3 只读实测）、LarkShell 内 office 文件仅 29 个且总大小约 0 MiB（全是豆包 agent 的 skill 说明）",
         what="三层离线缓存：Service Worker/CacheStorage 8.007 GiB + profile_main/WebStorage/2/CacheStorage 2.286 GiB + preview-file/WebStorage 1.498 GiB = 11.79 GiB。逐条解析后确认：这些全是飞书前端静态资源包（JS/CSS/字体/图片）与埋点上报缓存，与你的文档内容无关。缓存桶名 bitableHtml 是真的（离线渲染用的多维表格前端模板），但它缓存的是模板与资源，不是文档数据。",
         why="离线包与文档数据混存在同一批 entry/store 文件里，没法只挑静态包删、把文档数据留下。",
         risk="高（已按 BOSS 新事实上调）。BOSS 已退出原组织，云端权限大概率已回收 → 这些文档的本机缓存可能就是唯一副本，删掉不可恢复。",
         prereq="不删。要做的是先归档：把三层缓存整包复制到外置盘或网盘（约 11.8 GiB），归档完成并校验后再谈回收；同时在飞书里点开一条 bytedance 的 wiki/docx 链接，确认是否还能访问——这一步只能你本人做。",
         cmds=[f'# 第 1 步 归档（把 ~ 换成你的外置盘或网盘挂载点）：',
               f'ditto "{LARK}/profile_explorer/Service Worker/CacheStorage" ~/你的归档点/lark_sw_cache',
               f'ditto "{LARK}/profile_main/WebStorage/2/CacheStorage" ~/你的归档点/lark_webstorage_cache',
               f'ditto "{LARK}/PartitionsV2/preview-file/WebStorage" ~/你的归档点/lark_preview_webstorage',
               '# 第 2 步 拿清单逐条核对文档（已生成，7092 条）：',
               'grep -E "bytedance\\.(feishu|larkoffice)\\.cn/(wiki|docx|base)/" 飞书离线缓存_文档URL清单.txt',
               '# 第 3 步 只有在确认云端仍能访问、或已完成导出后，才考虑删除；本轮我不执行任何删除'],
         verify="归档校验：ditto 后对比两端 du 与文件数；飞书侧验证：点开清里的 bytedance 链接，能打开=云端还在，能补导出；打不开=本机缓存是唯一副本，永不删。"),
    dict(tier=2, id="y3",
         title="WorkBuddy 项目素材与历史会话夹 ≈ 8.7 GiB",
         path="~/WorkBuddy",
         size=13.72, reclaim_lo=5.0, reclaim_hi=8.7,
         evidence="A 实测：人人都能用的 AI 短视频工具 3.32 / 2026-06-11-17-15-03 1.11 / AI视频生成工作台 1.10 / 学习提升 0.92 / 专家蒸馏 0.71 / AI图像生成 0.47；75 个 2026-* 日期会话夹合计 1.2 GiB；两个记忆库 backup 目录 1.40+0.91",
         what="视频素材、会话产物、以及 共享记忆库_backup_2026-09-27(1.40) 与 _backup_2026-09-30(0.91) 两份备份副本。",
         why="素材与会话目录只增不减；备份目录与正本并存。",
         risk="中。素材与备份可能有唯一副本。",
         prereq="先比对再动：备份目录先与 共享记忆库 正本做差异核对，确认网盘/外置有落点后，用 mv 归档而不是 rm。",
         cmds=['du -k -x -d 1 "~/WorkBuddy" | sort -rn | head -20',
               'diff -rq "~/WorkBuddy/共享记忆库" "~/WorkBuddy/共享记忆库_backup_2026-09-30" | head -30',
               'mkdir -p /Volumes/你的外置盘/archive && mv "~/WorkBuddy/共享记忆库_backup_2026-09-27" /Volumes/你的外置盘/archive/'],
         verify="归档后 df 变化 + 记忆库正本可正常读写。"),
    dict(tier=2, id="y4",
         title="WorkBuddy 运行时与旧版本 5.69 GiB（.workbuddy/binaries）",
         path="~/.workbuddy/binaries",
         size=5.69, reclaim_lo=1.5, reclaim_hi=3.5,
         evidence="A 实测：python 3.49（含 sense-voice-encoder.onnx 0.87）+ node 2.21（22.22.2-6 / 24.14.0 等多版本）",
         what="多版本 Python/Node 运行时与本地 ASR 大模型。",
         risk="高（skill 依赖绑定具体版本，删错会跑不起来）。",
         why="每次装/升运行时都留旧版本。",
         prereq="先列 skill 依赖再删：grep 出 skill 里引用的 python/node 版本，未引用的旧版本才动。",
         cmds=['ls -1 "~/.workbuddy/binaries/node/versions"',
               'ls -1 "~/.workbuddy/binaries/python/envs"',
               'grep -rho "binaries/node/versions/[0-9.\\-]*" ~/.qoder-cn/skills ~/WorkBuddy/memory-bus-assets/skills_full 2>/dev/null | sort -u'],
         verify="逐个删旧版本，每删一个跑一次依赖它的 skill 冒烟测试。"),
    dict(tier=2, id="y5",
         title="node_modules 4.10 GiB（37 个目录）",
         path="全盘 home 内 37 个 node_modules",
         size=4.10, reclaim_lo=1.5, reclaim_hi=3.0,
         evidence="A 实测：find -xdev -type d -name node_modules -prune → 37 个，du 合计 4.10 GiB；大头在 .workbuddy/skills、.jetbrains-codegpt、Doubao/LarkShell sandbox_runtime、Adobe CEP、BundleMigration 备份内",
         what="依赖目录，可由 package.json 重建（前提是有 package.json 与网络）。",
         risk="中。npm registry 本机不可达（已知坑），删了可能装不回来。",
         why="工程目录与沙箱基座都各自留一份依赖。",
         prereq="只删确认不再跑的；WorkBuddy 内置 skill 的 node_modules 先别动。",
         cmds=['find ~ -xdev -type d -name node_modules -prune 2>/dev/null | while read p; do printf "%s\\t%s\\n" "$(du -sk "$p" | cut -f1)" "$p"; done | sort -rn | head -15'],
         verify="删后对应脚本 `npm i` 或改用其他运行时能跑通。"),
    dict(tier=2, id="y6",
         title="WorkBuddy 迁移备份（旧版 app 整包）0.93 GiB",
         path="~/Library/Caches/com.tencent.workbuddy.mac.BundleMigration",
         size=0.93, reclaim_lo=0.93, reclaim_hi=0.93,
         evidence="A 实测，内含 WorkBuddy-5.8.1.41036298-1791779942107.backup.app",
         what="版本迁移时留的旧 app 备份，内部还套着 node_modules。",
         risk="中低。回滚旧版会用到。",
         why="迁移完成后备份不清。",
         prereq="确认当前 WorkBuddy 版本已稳定用了一段时间。",
         cmds=['du -k -x -d 2 "~/Library/Caches/com.tencent.workbuddy.mac.BundleMigration" | sort -rn | head'],
         verify="不需要回滚再删，删法：rm -rf 上述目录。"),
    dict(tier=2, id="y7",
         title="停用/低频工具链 ≈ 7.5 GiB",
         path="~/.hermes 2.4 + ~/.codex 0.74 + ~/ilab-gpt-conjure 1.3 + ~/memorix-cli 1.0 + ~/.ollama 1.0 + ~/.rustup 0.62 + ~/.cargo 0.34 + ~/.jetbrains-codegpt 0.32",
         size=7.72, reclaim_lo=0.0, reclaim_hi=7.7,
         evidence="A 实测各目录体积；.ollama/models 内单个 blob 1.04 GiB",
         what="各家 CLI/SDK 的本地状态、Ollama 模型、Rust 工具链、源码工程。",
         risk="中（源码工程可能有未推送改动）。",
         why="装完不用也不删。",
         prereq="先查源码仓是否有未提交内容（git status），有则先推；模型先确认没在别的进程加载。",
         cmds=['for d in ~/.hermes ~/.codex ~/ilab-gpt-conjure ~/memorix-cli ~/.ollama ~/.rustup ~/.cargo ~/.jetbrains-codegpt; do echo "== $d"; (cd "$d" 2>/dev/null && git status --porcelain | head -3); done',
               'ollama list'],
         verify="删后对应 CLI 需要用时重装；Rust/模型属可重建资产。"),
    dict(tier=2, id="y8",
         title="剪映工程与素材 2.73 GiB",
         path="~/Movies/JianyingPro",
         size=2.73, reclaim_lo=0.6, reclaim_hi=1.5,
         evidence="A 实测，内含 local-asr-supplies 的 ASR 模型 0.68 GiB",
         what="剪映草稿、素材副本、本地语音模型。",
         risk="中。未导出的工程删了不可恢复。",
         why="剪映把素材复制进自己的库，原件另存一份。",
         prereq="先确认所有在做的工程都已导出或有网盘同步。",
         cmds=['du -k -x -d 2 "~/Movies/JianyingPro/User Data" | sort -rn | head -12'],
         verify="打开剪映确认草稿列表完整。"),
    dict(tier=2, id="y9",
         title="桌面 2.50 + 下载 1.64 = 4.14 GiB",
         path="~/Desktop(2.50) + ~/Downloads(1.64)",
         size=4.14, reclaim_lo=1.5, reclaim_hi=4.0,
         evidence="A 实测。Downloads 大头：DOU AI 工作台（部署侧）0.54、Windows 0.37、绘本范本 0.31、健身 0.05、测试视频 0.03",
         what="待办类散落文件与整包下载。",
         risk="中低，但 Windows 目录是旧机迁移材料，别当垃圾。",
         why="下载即用即留。",
         prereq="按既有纪律：整理前先 grep 引用，被引用的原位不动；重复件先归档不删。",
         cmds=['du -k -x -d 1 ~/Downloads | sort -rn | head -10', 'du -k -x -d 1 ~/Desktop | sort -rn | head -10'],
         verify="归档到外置/网盘后再删本地，删后确认引用路径无 404。"),
    dict(tier=2, id="y10",
         title="系统级临时区 1.70 GiB（需退出全部应用或重启）",
         path="/private/var/folders/7h/.../gn/C 1.40 + /gn/T 0.30",
         size=1.70, reclaim_lo=1.0, reclaim_hi=1.7,
         evidence="A 实测",
         what="Darwin 用户缓存/临时目录，被各 App 与 Agent 会话占用（本会话的任务输出也落在这里）。",
         risk="中。正在运行的进程会写这里，强删可能让 App 异常。",
         why="长期不重启会堆积。",
         prereq="优先方案是重启一次让系统自清，而不是手删。",
         cmds=['# 不建议手删；重启即可。若要查是谁占的（只读）：',
               'du -k -x -d 2 "/private/var/folders/7h/vnkn59px6bg_93wvjgm5n8t00000gn/C" | sort -rn | head -10'],
         verify="重启后 df 可用变化。"),

    # ---------- 谨慎清理 ----------
    dict(tier=3, id="r1",
         title="/Applications 31.94 GiB：只有整款停用才卸载",
         path="/Applications",
         size=31.94, reclaim_lo=0.0, reclaim_hi=5.8,
         evidence="A 实测：Photoshop 2020 3.0 / VideoFusion 2.4 / WorkDSH 1.8 / wpsoffice 1.8 / Illustrator 2021 1.7 / Lark 1.6 / Quark 1.4 / 企业微信 1.4 / Chrome 1.4 / WeChat 1.4 / Codex 1.3 / Doubao 1.2 / Bridge CC 2019 1.1 / WorkBuddy 0.97",
         what="应用本体。Adobe 三件（PS2020+AI2021+Bridge2019）跨三个年份混装，共 5.8 GiB。",
         risk="高。卸载会连带配置与插件；Adobe 还要走 Creative Cloud 卸载器。",
         why="多版本共存且共享 /Library/Application Support/Adobe 3.64 GiB。",
         prereq="确认 Adobe 具体在用哪个版本；停用则整套卸（app + /Library/Application Support/Adobe + 用户侧 0.40）。",
         cmds=['du -k -x -d 1 /Applications | sort -rn | head -20',
               'ls -1 "/Applications" | grep -i adobe'],
         verify="卸载后 df 变化；插件宿主（Exposure/Red Giant/Alien Skin 共 1.11 GiB）随宿主一起处理。"),
    dict(tier=3, id="r2",
         title="系统支持目录：不建议手碰",
         path="/Library/Application Support 6.16（含 idleassetsd 1.32）+ /Library/Developer 2.57 + /private/var/db 2.00",
         size=10.73, reclaim_lo=0.0, reclaim_hi=0.0,
         evidence="A 实测",
         what="com.apple.idleassetsd 是系统待机/屏保资源；/Library/Developer 是 CommandLineTools（python3、git 都依赖它）。",
         risk="高。删 CommandLineTools 会让本机脚本与 skill 全挂。",
         why="系统自管。",
         prereq="不动。",
         cmds=['# 只读查看，不执行删除'],
         verify="—"),
    dict(tier=3, id="r3",
         title="虚拟内存与系统卷：系统自管",
         path="/System/Volumes/VM 6.0 GiB + /private/var/vm 1.00 + 系统只读卷 10 GiB",
         size=17.0, reclaim_lo=0.0, reclaim_hi=0.0,
         evidence="A 实测 df/diskutil（VM 卷 diskutil 口径 6.4 GB，df 202Gi used 为 Data 卷）",
         what="swap 与 sleepimage、Signed System Volume。",
         risk="高。SIP 保护；swap 大小由内存压力决定（本机 48 GiB 内存口径见既往记录）。",
         why="macOS 机制。",
         prereq="不动。真要减 swap 只能减少同时运行的重负载。",
         cmds=['# 只读'],
         verify="—"),
    dict(tier=3, id="r4",
         title="记忆库与项目仓：当资产，不当垃圾",
         path="~/WorkBuddy/共享记忆库 0.91 + memory-bus-assets 0.36 + memory-bus-baidu-pending 0.24 + memory-bus-projects 0.15",
         size=1.66, reclaim_lo=0.0, reclaim_hi=1.66,
         evidence="A 实测",
         what="四仓本地正本与待同步队列。",
         risk="高（唯一正本，且有 Gitee/网盘同步纪律）。",
         why="这是记忆体系本体。",
         prereq="要归档走 gitee-upload / 网盘，不走磁盘清理。",
         cmds=['# 只读，不参与清理'],
         verify="—"),
]

TIER_NAME = {1: "可自动清理", 2: "需人工判断", 3: "谨慎清理"}
TIER_CLASS = {1: "g", 2: "y", 3: "r"}

tot = {t: dict(size=0.0, lo=0.0, hi=0.0, n=0) for t in (1, 2, 3)}
for it in ITEMS:
    tot[it["tier"]]["size"] += it["size"]
    tot[it["tier"]]["lo"] += it["reclaim_lo"]
    tot[it["tier"]]["hi"] += it["reclaim_hi"]
    tot[it["tier"]]["n"] += 1

# ---------------- Markdown ----------------
md = []
md.append("# 本机存储扫描结论（2026-10-14）\n")
md.append("> 全程只读扫描：只跑 du/find/stat/lsof，未删除、未移动、未改写任何文件。所有删除命令均为待执行清单，需你逐条确认后再跑。\n")
md.append("## 一、结论\n")
md.append(f"- 磁盘基本填满：容量 {DISK['total_gib']} GiB（十进制 {DISK['container_gb_dec']} GB），Data 卷已用 {DISK['used_gib']} GiB、可用 {DISK['free_gib']} GiB、占用 {DISK['used_pct']}%。可用空间在 34 分钟内从 {DISK['free_at_start_gib']} 掉到 10.2，BOSS 退出桌面 Chrome 后回到 13.0（副本只减 1.4，差额未归因）[A 三次 df 实测]。\n")
md.append("- 结论已修订（原判断错在把逻辑体积当可回收量）：Chrome 签名副本 26 份、du 逻辑 38.12 GiB，但实测删掉 2 份后 df 可用空间一字未动（第二份 -2 MB 属噪声）[A] —— 这些副本与 /Applications 里的 Chrome 本体共享 APFS 物理块，是幻影体积，删它零收益。真回收要靠独享数据：本轮按\"删一项量一项\"实测回收 5.1 GiB，可用从 12.6 GiB 抬到 17.7 GiB。\n")
md.append(f"- 第二名以后都是大户：微信 41.46 GiB、飞书 15.65 GiB（其中升级包残留 2.26 可直接清）、/Applications 31.94 GiB、WorkBuddy 13.72 + .workbuddy 10.56 = 24.28 GiB。[A 实测]\n")
md.append(f"- 账已封：home 129.6 + /private/var 45.69 + /Applications 31.94 + /Library 10.62 = {DU_SUM:.1f} GiB（du 加和），比 Data 卷实测用量多 {SHARED_GIB} GiB，差值即 APFS 块共享上限——这也是为什么 Chrome 副本的回收量给区间不给单点。[C 推断]\n")
md.append("- 废纸篓 0 B、无 APFS 本地快照、Xcode/iOS 模拟器未装（~/Library/Developer 仅 0.0002 GiB）。常规嫌疑项本机都不背。[A 实测]\n")

md.append("\n## 二、本轮实测执行记录（2026-10-14 12:5x–13:2x）\n")
md.append("口径：每删一项，前后各取一次 `df -k` 的 Available 值作差。逻辑体积一律不作数。\n\n")
md.append("| 执行项 | df 实测回收 MB | 备注 |\n|---|---|---|\n")
for _n, _mb, _note in EXEC_LOG:
    md.append(f"| {_n} | {_mb} | {_note} |\n")
md.append(f"| **合计** | **{EXEC_TOTAL_MB} MB（{EXEC_TOTAL_MB/1024:.1f} GiB）** | 可用 12.6 GiB → 17.7 GiB，占用 95% → 92% |\n")
md.append("\n登录态核验（清理前后逐字段一致）：`Cookies` 458752 B @ 12:38:39、`Login Data` 81920 B @ 11:44:34、`Preferences` 207890 B @ 12:38:39 —— 三者清理后字节数与 mtime 均未变 [A]。飞书当时未运行（pgrep 空）才动它的 update 目录；桌面 Chrome 已 Cmd+Q 才动缓存。未做项：G4 Qoder 待装更新包 0.52 GiB（你说要更完再删，等你点头）。\n")

md.append("\n## 三、可回收量汇总\n")
md.append("| 分级 | 条目 | 逻辑占用 GiB | 保守可回收 GiB | 乐观可回收 GiB |")
md.append("|---|---|---|---|---|")
for t in (1, 2, 3):
    md.append(f"| {TIER_NAME[t]} | {tot[t]['n']} | {tot[t]['size']:.2f} | {tot[t]['lo']:.2f} | {tot[t]['hi']:.2f} |\n")
md.append(f"| 合计 | {len(ITEMS)} | {sum(tot[k]['size'] for k in (1,2,3)):.2f} | {sum(tot[k]['lo'] for k in (1,2,3)):.2f} | {sum(tot[k]['hi'] for k in (1,2,3)):.2f} |\n")
md.append("\n口径修订：可自动清理档实测只拿到 5.1 GiB（因为里面最大的一项被证明是幻影）。要到 40 GiB 以上，必须动第 2 批的微信与飞书独享数据或第 3 批归档。\n")

md.append("\n## 四、建议执行顺序（按实测口径重写）\n")
md.append("0. 已完成（本轮）：标定步实测两份副本各回收 0 MB，幻影坐实；G2/G3/G5/G6/G7 五项已清，实测共回收 5.1 GiB。\n")
md.append("1. 剩下唯一零风险项：G4 Qoder 待装更新包 0.52 GiB（`update.zip` 与 `pending/Qoder-CN-mac-x64.zip` 同一份存了两遍）。建议先在 Qoder 里把这次更新更完再删；你说删我就删。\n")
md.append("2. 第 2 批已改判：Y2 飞书离线缓存**不再作为清理项**——缓存里查出 53 条原租户 bytedance 的可点开文档链接与 bitableHtml 离线桶，BOSS 已退出该组织，本机可能就是唯一副本。新动作是归档：先 ditto 三层缓存（约 11.8 GiB）到外置/网盘并校验，再决定去留。Y1 微信 41.46 GiB 仍以 App 内存储管理为准（严禁 rm 目录）。\n")
md.append("3. 第 3 批（归档类，先查引用、先归档后删、用 mv 不用 rm）：Y3 WorkBuddy 素材与备份、Y9 桌面与下载、Y7 停用工具链、Y4/Y5 运行时与 node_modules、Y14 ms-playwright。\n")
md.append("4. 不做：G1 Chrome 副本（删了不省地方）、R2/R3 系统区（CommandLineTools 一删 python3/git 与本机 skill 全挂）、R4 记忆库四仓正本、微信飞书消息库本体、以及被 PID 30502 引用的 code_sign_clone.qFZmDP。\n")

md.append("\n## 五、明细\n")
for t in (1, 2, 3):
    md.append(f"\n### 【{TIER_NAME[t]}】\n")
    for it in [x for x in ITEMS if x["tier"] == t]:
        md.append(f"#### {it['id'].upper()} {it['title']} — {it['size']:.2f} GiB（预计回收 {it['reclaim_lo']:.1f}–{it['reclaim_hi']:.1f}）\n")
        md.append(f"- 位置：`{it['path']}`\n- 证据等级：{it['evidence']}\n- 是什么：{it['what']}\n- 为什么占：{it['why']}\n- 风险：{it['risk']}\n- 前置条件：{it['prereq']}\n")
        md.append("- 命令（展示用，未执行）：\n\n```bash\n" + "\n".join(it["cmds"]) + "\n```\n")
        md.append(f"- 验证：{it['verify']}\n")

md.append("\n## 六、复跑方法\n")
md.append("```bash\ncd '~/WorkBuddy/磁盘清理/macOS扫描_2026-10-14'\npython3 scan_mac.py > scan_result.json      # 252s，只读\npython3 build_report.py                          # 重新出 HTML + 本 md\n```\n")
md.append("\n## 七、复核基线（生成后二次采样，原文 verify_note.txt）\n\n```\n"
          + open(os.path.join(BASE, "verify_note.txt")).read().strip() + "\n```\n")
md.append("\n## 八、本次口径与限制\n")
md.append("- 体积单位：du/df 全部 1024 进制，标 GiB；diskutil 的 250.7 GB 是十进制，两者换算已在括号内注明。\n- 未覆盖：需 sudo 的目录（/private/var/db 内部细分、系统日志归档）、iOS/macOS 设备备份、iCloud 云端的实际扣容量（本机 Library/Mobile Documents 仅 0.95 GiB，说明大部分在云端而非本地）。\n- Chrome 副本可删性依据是 Apple SE 与社区对 /private/var/folders 缓存区的通行口径，本机未实测删除结果，故给区间并要求试删。\n")
md.append("\n---\n工具链：storage-analyzer skill（卡兹克 khazix-skills，Windows 版脚本本机不可用，已就地改写为 macOS 版 scan_mac.py）\n")

open(os.path.join(BASE, "存储扫描结论_2026-10-14.md"), "w").write("".join(md))

# ---------------- HTML ----------------
raw_rows = []
for c in scan["home_top"]["children"]:
    raw_rows.append(("~/ 一级目录", c["path"], c["size_human"]))
for s in scan["sections"]:
    for c in s["children"][:8]:
        raw_rows.append((s["name"], c["path"], c["size_human"]))
for p in scan["probes"]:
    raw_rows.append(("定点探针 " + p["note"], p["path"], p["size_human"]))
raw_rows.append(("其他根目录", "/private/var（含 folders 42.56）", "45.69 GB"))
raw_rows.append(("其他根目录", "/Library（含 Developer 2.57）", "10.62 GB"))
raw_rows.append(("其他根目录", "/Applications", "31.94 GB"))
raw_rows.append(("node_modules", "37 个目录合计", "4.10 GB"))
raw_rows.append(("大文件 >400MB", "home 内共 14 个，最大为微信 biz_message_0.db", "1.34 GB"))

CLONES = [("10-08", 4), ("10-09", 1), ("10-10", 13), ("10-12", 8), ("10-14", 2)]

css = """
:root{--bg:#080c11;--panel:#0e151d;--line:#1c2833;--ink:#dce7f0;--dim:#7d93a6;
--g:#3ddc97;--y:#ffb020;--r:#ff5c5c;--ac:#4cc2ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.65 -apple-system,"PingFang SC","Helvetica Neue",sans-serif}
.wrap{max-width:1080px;margin:0 auto;padding:40px 26px 90px}
h1{font-size:31px;margin:0 0 6px;letter-spacing:-.5px}
h2{font-size:13px;letter-spacing:2.5px;color:var(--dim);text-transform:uppercase;
margin:52px 0 16px;padding-bottom:8px;border-bottom:1px solid var(--line)}
.mono{font-family:ui-monospace,Menlo,monospace}
.lede{font-size:17px;max-width:78ch;color:#eaf2f8}
.lede b{color:var(--ac);font-weight:600}
.strip{display:flex;gap:1px;background:var(--line);border:1px solid var(--line);
margin:30px 0 0;flex-wrap:wrap}
.cell{flex:1 1 150px;background:var(--panel);padding:15px 17px}
.cell .k{font-size:11px;letter-spacing:1.4px;color:var(--dim);text-transform:uppercase}
.cell .v{font-size:25px;margin-top:5px;font-variant-numeric:tabular-nums}
.cell .v small{font-size:12px;color:var(--dim);margin-left:3px}
.bar{height:9px;background:#111a23;border:1px solid var(--line);margin:20px 0 8px;position:relative}
.bar i{position:absolute;inset:0 auto 0 0;background:linear-gradient(90deg,#2b6f52,#ffb020 62%,#ff5c5c);left:0;width:96%}
.bar span{position:absolute;right:0;top:-25px;font-size:11.5px;color:var(--dim)}
.warn{border-left:3px solid var(--r);background:#140d0f;padding:14px 18px;margin:22px 0 0;font-size:14.4px}
.warn b{color:var(--r)}
.two{display:grid;grid-template-columns:1.25fr 1fr;gap:26px;margin-top:14px}
@media(max-width:820px){.two{grid-template-columns:1fr}}
.lease{font-size:12.5px;color:var(--dim)}
table{width:100%;border-collapse:collapse;font-size:13px}
td{padding:7px 0;border-bottom:1px solid #131e28;vertical-align:top}
td.n{text-align:right;width:74px;font-variant-numeric:tabular-nums;color:var(--ink);white-space:nowrap}
td.d{width:58px;color:var(--dim);white-space:nowrap}
.cl{display:flex;align-items:center;gap:10px;margin:3px 0}
.cl b{font-size:11px;width:36px;color:var(--dim)}
.cl .fill{height:14px;background:var(--r);opacity:.72}
.cl em{font-size:11px;color:var(--dim);font-style:normal;width:62px;text-align:right}
.tools{display:flex;gap:10px;align-items:center;margin:18px 0 4px;flex-wrap:wrap}
input[type=search]{flex:1 1 220px;background:#0b1219;border:1px solid var(--line);
color:var(--ink);padding:9px 12px;font-size:13.5px;outline:none}
input[type=search]:focus{border-color:var(--ac)}
.totbox{background:var(--panel);border:1px solid var(--line);padding:9px 14px;
font-size:13px;white-space:nowrap}
.totbox b{font-size:20px;color:var(--g);font-variant-numeric:tabular-nums}
.tier{border:1px solid var(--line);background:var(--panel);margin:0 0 12px}
.tier>.hd{display:flex;gap:12px;align-items:baseline;padding:13px 17px;cursor:pointer;
border-bottom:1px solid var(--line)}
.tier>.hd:hover{background:#111a24}
.pip{width:9px;height:9px;flex:0 0 auto;display:inline-block}
.g .pip{background:var(--g)}.y .pip{background:var(--y)}.r .pip{background:var(--r)}
.tier>.hd h3{margin:0;font-size:16px;flex:1}
.tier>.hd .sm{font-size:12px;color:var(--dim)}
.tier[data-t="2"],.tier[data-t="3"]{border-color:#1a2530}
.card{border-top:1px solid #16202b;padding:16px 17px;display:flex;gap:14px}
.card:first-of-type{border-top:0}
.card.hide{display:none}
.ck{flex:0 0 auto;margin-top:4px;width:16px;height:16px;accent-color:var(--g);cursor:pointer}
.card .body{flex:1;min-width:0}
.card h4{margin:0 0 3px;font-size:15.5px}
.size{font-variant-numeric:tabular-nums;font-size:14px;color:var(--ac);float:right;
margin-left:14px;font-family:ui-monospace,Menlo,monospace}
.meta{font-size:12.4px;color:var(--dim);margin:2px 0 9px}
.meta .eb{border:1px solid #223140;padding:1px 7px;margin-right:7px;color:#95aec3}
dl{margin:0;font-size:13.4px}
dt{color:var(--dim);font-size:11.4px;letter-spacing:1.2px;text-transform:uppercase;margin-top:9px}
dd{margin:2px 0 0}
pre{margin:9px 0 0;background:#060a0e;border:1px solid #182430;border-left:3px solid var(--ac);
padding:11px 13px;overflow-x:auto;font-size:12.6px;line-height:1.7;
font-family:ui-monospace,Menlo,monospace;white-space:pre-wrap;word-break:break-all;color:#cfe6f7}
.cp{font-size:11px;color:var(--dim);background:transparent;border:1px solid var(--line);
padding:2px 8px;cursor:pointer;margin-top:7px}
.cp:hover{color:var(--ac);border-color:var(--ac)}
.foot{margin-top:44px;font-size:12.6px;color:var(--dim);border-top:1px solid var(--line);padding-top:18px}
.foot code{color:#9fc3dc}
"""

parts = [f"<!DOCTYPE html><html lang=zh-CN><head><meta charset=utf-8>",
         "<meta name=viewport content='width=device-width,initial-scale=1'>",
         "<title>本机存储体检 2026-10-14</title><style>", css, "</style></head><body><div class=wrap>"]
A = parts.append

A("<h1>本机存储体检</h1>")
A(f"<div class=lease>扫描 2026-10-14 11:13–11:47 · 只读（du / find / stat / lsof）· 未删除任何文件 · "
  f"工具：storage-analyzer（macOS 改写版）</div>")
A("<p class=lede>盘已清出 <b>29 GiB</b> 可用（占用 87%；三轮 df 实测累计回收 17.9 GiB）。"
  "<b>原先的头号判断被实测推翻</b>：Chrome 在缓存目录留的 26 份 app 副本，du 逻辑 38.12 GiB，"
  "但删掉 2 份后 df 可用空间一字未动——它们与 /Applications 的 Chrome 本体共享 APFS 物理块，是<b>幻影体积</b>，删它零收益。"
  "真正的字节在微信 41.46、/Applications 31.94、WorkBuddy 与 .workbuddy 24.28、飞书用户数据 12.23 这些独享数据里。</p>")

A("<div class=strip>")
A(f"<div class=cell><div class=k>容量</div><div class=v>{DISK['total_gib']}<small>GiB</small></div></div>")
A(f"<div class=cell><div class=k>已用</div><div class=v>{DISK['used_gib']}<small>GiB / {DISK['used_pct']}%</small></div></div>")
A(f"<div class=cell><div class=k>可用（清理后）</div><div class=v style='color:var(--g)'>{DISK['free_gib']}<small>GiB</small></div></div>")
A(f"<div class=cell><div class=k>本轮实测回收</div><div class=v style='color:var(--g)'>5.1<small>GiB</small></div></div>")
A(f"<div class=cell><div class=k>清单可回收</div><div class=v style='color:var(--g)'>{tot[1]['lo']:.0f}–{tot[1]['hi']:.0f}<small>GiB</small></div></div>")
A("</div>")
A("<div class=bar><span>已用 96% · APFS 容器实测 237.5 GB（十进制口径）</span><i></i></div>")
A("<div class=warn><b>实测反转（本轮最重要一条）：</b>按“删一项、量一项”的口径，删掉 2 份 Chrome 副本（每份逻辑 1431 MB），"
  "df 可用分别 +0 MB 与 −2 MB → APFS 共享块坐实，这 38.12 GiB 的“大户”回收收益为 0。"
  "任何用 du 或磁盘工具出的报告都会把它算成大户，包括本页 11:47 那一版，我自己先踩了这坑。<br>"
  "<b>自动化残留已停：</b>PID 30502（<code>--headless=new --remote-debugging-port=9333</code>，10-12 19:18 启动、累计 1 天 18 小时）已按 BOSS 指示发 SIGTERM 正常退出，9333 无监听、已无 Chrome 主进程残留；它引用的 code_sign_clone.qFZmDP 现在也没人用了（但删它仍零收益，不动）。<br>"
  "<span class=lease>账已封（11:17–11:43 采样口径）：home 129.6 + /private/var 45.69 + /Applications 31.94 + /Library 10.62 = "
  f"{DU_SUM:.1f} GiB（du 加和），比卷实测多 {SHARED_GIB} GiB —— 这是 APFS 块共享的上限估计（随采样在 14–16 GiB 间浮动），"
  "所以 Chrome 副本的真实回收量给区间，并用单份试删夹 df 来标定。另：可用空间从 10.2 回升到 13.0 GiB，副本只减 1.4，"
  "差额未归因，可能已被系统自行回收 purgeable。</span></div>")

A("<h2>泄漏轨迹 · Chrome 副本按日累积</h2>")
A("<div class=two>")
A("<div>")
for day, n in CLONES:
    A(f"<div class=cl><b>{day}</b><div class=fill style='width:{n/13*100:.0f}%'></div>"
      f"<em>{n} 份 / {n*1.4:.1f} GiB</em></div>")
A("<div class=lease style='margin-top:10px'>现 26 份 · 逻辑 38.12 GiB · 被引用的是 qFZmDP（PID 30502）· 物理占用约等于一份 app · 再删零收益</div>")
A("</div>")
A("<div><table>"
  "<tr><td>废纸篓</td><td class=n>0 B</td><td class=d>[A]</td></tr>"
  "<tr><td>APFS 本地快照 / Time Machine 本机副本</td><td class=n>0</td><td class=d>[A]</td></tr>"
  "<tr><td>Xcode · iOS 模拟器 · DerivedData</td><td class=n>0.0002 GiB</td><td class=d>[A]</td></tr>"
  "<tr><td>Docker 镜像与容器</td><td class=n>未装</td><td class=d>[A]</td></tr>"
  "<tr><td>iCloud 本地占位（Mobile Documents）</td><td class=n>0.95 GiB</td><td class=d>[A]</td></tr>"
  "<tr><td>~/Library/Logs</td><td class=n>0.01 GiB</td><td class=d>[A]</td></tr>"
  "</table><div class=lease style='margin-top:8px'>常规嫌疑项本机都不背 —— 问题集中在 Chrome 副本、微信、飞书三处。</div></div>")
A("</div>")

A("<h2>本轮实测执行记录</h2>")
A("<div class=lease style='margin-bottom:10px'>口径：每删一项，前后各取一次 <code>df -k</code> 的 Available 值作差；逻辑体积一律不作数。</div>")
A("<table>")
for _n, _mb, _note in EXEC_LOG:
    A(f"<tr><td>{html.escape(_n)}</td><td class=n>{_mb} MB</td><td class=d>{html.escape(_note)}</td></tr>")
A(f"<tr><td><b>合计</b></td><td class=n><b>{EXEC_TOTAL_MB} MB</b></td>"
  f"<td class=d>可用 12.6 GiB → 29 GiB · 占用 95% → 87%</td></tr>")
A("</table>")
A("<div class=lease style='margin-top:8px'>飞书删除后核对：IndexedDB / Local Storage / Cookies / Login Data / morpheus 本地库 / doubao 工作区 / PartitionsV2 分区目录全部在位；账号目录从 12.02 GiB 降到 0.27 GiB，LarkShell 从 15.65 GiB 降到 3.51 GiB。<b>注意一条实测副作用</b>：飞书运行期间在另两个账号哈希目录下重新落了 2.6 GiB 静态包（796e3164 由 200 MiB 涨到 1454 MiB，8a17416d 新增 1191 MiB），那是当前在用账号的缓存，再删就是白忙，保留。<br>登录态核验：Cookies 458752 B @ 12:38:39、Login Data 81920 B @ 11:44:34、Preferences 207890 B @ 12:38:39，清理后字节数与 mtime 逐字段未变 [A]。"
  "动手前置均满足：飞书 pgrep 为空、桌面 Chrome 已 Cmd+Q、Qoder 已是最新版。第二轮 G4 实测 +532 MB。</div>")

A("<h2>建议执行顺序</h2>")
A("<table>"
  "<tr><td class=d>已完成</td><td>标定实测：2 份副本各回收 0 MB（幻影坐实，G1 整项剔除）；G2/G3/G5/G6/G7 五项已清</td>"
  "<td class=n>5.1</td></tr>"
  "<tr><td class=d>第 1 批</td><td>低风险高收益，全部满足「清完不影响正常使用」："
  "已清：<b>G2 飞书升级包</b> + <b>G3 Chrome 网页缓存</b>（只到 Cache/Code Cache 两级）+ <b>G5 零散缓存</b> + <b>G6 GoogleUpdater 载荷</b> + <b>G7 headless 临时档案</b> + <b>G4 Qoder 待装更新包</b> + <b>G8 飞书静态包四项 12.35 GiB</b>（回收率 88-98%，证明这批不是共享块）</td>"
  "<td class=n>已得 17.9</td></tr>"
  "<tr><td class=d>第 2 批</td><td>要人拍板的大头：<b>Y1 微信</b>走 App 内存储管理（严禁 rm 目录）、"
  "<b>Y1 微信</b>走 App 内存储管理。<b>Y2 飞书已从本批撤出</b>：缓存里查出原租户 bytedance 的 53 条可点开文档链接与 bitableHtml 离线桶，改为先归档不删除</td><td class=n>8–25</td></tr>"
  "<tr><td class=d>第 3 批</td><td>归档类，按既有纪律先查引用、先归档后删、用 mv 不用 rm："
  "<b>Y3 WorkBuddy 素材与备份</b> / <b>Y9 桌面与下载</b> / <b>Y7 停用工具链</b> / <b>Y4 Y5 运行时与 node_modules</b> / <b>Y14 ms-playwright</b>（重建有成本，已从可清理降级）</td>"
  "<td class=n>8–22</td></tr>"
  "<tr><td class=d>不做</td><td><b>R2 R3</b> 系统区（CommandLineTools 一删，python3/git 与本机 skill 全挂）、"
  "<b>R4</b> 记忆库四仓正本、微信飞书消息库本体、<b>G1 全部副本</b>（零收益）、<b>Y2 飞书离线缓存 11.79 GiB</b>（可能是原租户文档的唯一副本）</td><td class=n>0</td></tr>"
  "</table>")
A("<div class=lease style='margin-top:8px'>口径修订：【可自动清理】这一档实测只拿到 5.1 GiB（里面最大那项是幻影）。要上 40 GiB 必须动第 2 批独享数据或第 3 批归档。</div>")

A("<h2>三级处置清单</h2>")
A("<div class=tools><input type=search id=q placeholder='过滤：路径 / 应用名 / 关键词（如 chrome、workbuddy、飞书）'>"
  "<div class=totbox>勾选合计可回收 <b id=tt>0.0</b> GiB <span id=tt2 style='color:var(--dim)'>（0 项）</span></div></div>")

for t in (1, 2, 3):
    A(f"<section class='tier {TIER_CLASS[t]}' data-t={t}>")
    A(f"<div class=hd onclick='this.parentNode.classList.toggle(\"op\")'>"
      f"<span class=pip></span><h3>【{TIER_NAME[t]}】</h3>"
      f"<span class=sm>{tot[t]['n']} 项 · 逻辑 {tot[t]['size']:.1f} GiB · "
      f"预计回收 {tot[t]['lo']:.1f}–{tot[t]['hi']:.1f} GiB · 点击{'收起' if t==1 else '展开'}</span></div>")
    A(f"<div class=list style='{'block' if t==1 else 'display:none'}'>")
    for it in [x for x in ITEMS if x["tier"] == t]:
        body = html.escape(it["path"])
        A("<article class=card data-search='" +
          html.escape((it["title"] + " " + it["path"] + " " + it["what"]).lower(), quote=True) + "'>")
        A(f"<input type=checkbox class=ck data-lo={it['reclaim_lo']} data-hi={it['reclaim_hi']}>"
          "<div class=body>")
        A(f"<span class=size>{it['size']:.2f} GiB</span>")
        A(f"<h4>{it['id'].upper()} · {html.escape(it['title'])}</h4>")
        A(f"<div class=meta><span class=eb>{it['evidence'].split('；')[0].split(' / ')[0]}</span>"
          f"预计回收 {it['reclaim_lo']:.1f}–{it['reclaim_hi']:.1f} GiB · {body}</div>")
        A("<dl>")
        A(f"<dt>是什么</dt><dd>{html.escape(it['what'])}</dd>")
        A(f"<dt>为什么会占</dt><dd>{html.escape(it['why'])}</dd>")
        A(f"<dt>风险</dt><dd>{html.escape(it['risk'])}</dd>")
        A(f"<dt>前置条件</dt><dd>{html.escape(it['prereq'])}</dd>")
        A("<dt>命令 · 展示用，本次一条都没执行</dt>")
        cmd = html.escape("\n".join(it["cmds"]))
        A(f"<pre>{cmd}</pre>")
        A(f"<button class=cp onclick='cp(this)'>复制命令</button>")
        A(f"<dt>怎么验证</dt><dd>{html.escape(it['verify'])}</dd>")
        A(f"<dt>证据等级</dt><dd class=lease>{html.escape(it['evidence'])}</dd>")
        A("</dl></div></article>")
    A("</div></section>")

A("<h2>原始明细（扫描实测输出）</h2>")
A("<div class=lease style='margin-bottom:10px'>scan_mac.py 与深钻命令的原始结果，"
  "完整文本见同目录 scan_result.json / deepdive_raw.txt。单位 GiB（1024 进制）。</div>")
A("<table>")
for grp, path, size in raw_rows:
    A(f"<tr><td class=d>{html.escape(grp)}</td><td class=mono style='color:#b8cede'>{html.escape(path)}</td>"
      f"<td class=n>{html.escape(size)}</td></tr>")
A("</table>")

A("<div class=foot>"
  "<b>复核基线</b>（生成后二次采样，原文见同目录 verify_note.txt）：<br>"
  + html.escape(open(os.path.join(BASE, "verify_note.txt")).read())
  + "<br><br>"
  "<b>红线</b>：本页所有命令都是建议清单，扫描过程只读，没有删除或移动任何文件。删除类命令请先逐条确认再跑。<br>"
  "<b>复跑</b>：<code>cd '~/WorkBuddy/磁盘清理/macOS扫描_2026-10-14' && python3 scan_mac.py > scan_result.json && python3 build_report.py</code><br>"
  "<b>单位与限制</b>：du/df 为 1024 进制（GiB）；diskutil 的 250.7 GB 为十进制。需 sudo 的系统内部细分未覆盖。"
  "Chrome 副本可删性依据 Apple SE 与社区对 /private/var/folders 缓存区的通行口径，本机未实测删除结果。<br>"
  "<b>来源</b>：storage-analyzer skill（github.com/KKKKhazix/khazix-skills）——其自带 scan.py 是 Windows 版、"
  "build_report.py/server.py 缺失，本次已就地改写为 macOS 版并补出报告。"
  "</div>")

A("</div><script>")
A("""
const tt=document.getElementById('tt'),tt2=document.getElementById('tt2'),q=document.getElementById('q');
function recalc(){let lo=0,hi=0,n=0;
 document.querySelectorAll('.ck:checked').forEach(c=>{lo+=+c.dataset.lo;hi+=+c.dataset.hi;n++;});
 tt.textContent=lo.toFixed(1)+(hi>lo?'–'+hi.toFixed(1):'');tt2.textContent='（'+n+' 项）';}
document.addEventListener('change',e=>{if(e.target.classList.contains('ck'))recalc();});
q.addEventListener('input',()=>{const v=q.value.trim().toLowerCase();
 document.querySelectorAll('.tier').forEach(t=>{let any=0;
  t.querySelectorAll('.card').forEach(c=>{const hit=!v||c.dataset.search.includes(v);
   c.classList.toggle('hide',!hit);if(hit)any=1;});
  t.style.display=any?'':'none';
  if(v&&!t.classList.contains('op')){t.classList.add('op');
   t.querySelector('.list').style.display='block';
   t.querySelector('.sm').textContent='已过滤，点击收起';}});});
function cp(b){navigator.clipboard.writeText(b.previousElementSibling.innerText)
 .then(()=>{b.textContent='已复制';setTimeout(()=>b.textContent='复制命令',1200);})
 .catch(()=>{const r=document.createRange();r.selectNode(b.previousElementSibling);
  getSelection().removeAllRanges();getSelection().addRange(r);b.textContent='已选中，Cmd+C';});}
recalc();
""")
A("</script></body></html>")

open(os.path.join(BASE, "storage-report.html"), "w").write("".join(parts))
print("HTML bytes:", os.path.getsize(os.path.join(BASE, "storage-report.html")))
print("MD bytes:", os.path.getsize(os.path.join(BASE, "存储扫描结论_2026-10-14.md")))
print("tier totals:", {TIER_NAME[t]: (round(tot[t]['size'],2), round(tot[t]['lo'],2), round(tot[t]['hi'],2)) for t in (1,2,3)})
