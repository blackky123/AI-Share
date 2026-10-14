# macOS 侧实测补充（号主自己踩出来的，不是上游文档）

这份是号主在自己那台 2018 款 256 GB 的 MacBook Pro 上真跑出来的记录，与上游 `references/macos.md` 互补：上游讲用法，这份讲坑。

## 先确认你装的是完整版

上游 `SKILL.md` 是 11410 字节、`scripts/scan.py` 是 11146 字节。号主本机原先装的那份分别是 2412 与 9428 字节，是个精简版，缺 `server.py`（网页里一键删除）与报告模板，跑起来才发现功能不全。**装完先比字节数，别信文件名。**

## 只读体检的六条命令

```bash
df -k /System/Volumes/Data                              # 可用空间取 KB 再换算，别用 df -h 目测
du -sh ~/* ~/.[a-z]* 2>/dev/null | sort -h | tail -20    # 家目录一级大头（含隐藏目录）
du -sh ~/Library/Caches/* 2>/dev/null | sort -h | tail -10   # 缓存里到底谁最大
du -sh ~/Library/Developer 2>/dev/null                   # 模拟器与旧 Xcode 常年的重灾区
tmutil listlocalsnapshots /                              # APFS 本地快照，只返回表头就是没有
du -sh ~/.Trash 2>/dev/null                              # 废纸篓
```

## 五个真实踩坑

1. **隐藏目录才是大头。** 图形界面看不到 `~/.workbuddy`、`~/.hermes` 这一类，实测比桌面加下载夹大一个数量级。
2. **缓存常常是长尾。** 号主这台 4.3 GB 的 `~/Library/Caches`，最大单项只有 52 MB，逐个清是白费力气。先看最大项有多大，再决定要不要清。
3. **逻辑体积会骗人。** Chrome 的签名副本按 `du` 算 38.12 GiB，实测删掉两份，可用空间一次没动、一次负 2 MB。原因是 APFS 共享块，同一份数据被两处引用各自计数。**判回收量只认 `df` 差值。**
4. **废纸篓删了不等于空间回来。** macOS 删除默认进废纸篓，磁盘见底时这一步让后续操作更危险。见底时直接删。
5. **被进程引用的目录不是残留。** 有份"看着是垃圾"的副本，其实被一个跑了一天多的无头浏览器进程引用着。动手前先 `lsof` 或查进程列表。

## 报告生成脚本的口径

`scripts/build_report_mac.py` 是号主在 macOS 上实际产出报告用的那份（上游 `build_report.py` 是通用版，两者并存）。输出单文件 HTML，读法固定：磁盘总览 → 占用排行 → 执行建议 → 三档可折叠卡片 → 长期建议。

两点要求：估算一律给区间不给单点（共享块让单点必然不准）；报告里必须写明哪些没验过，比如没做真机截图自检时，布局以真机打开为准。

## 与 Windows 侧的差异

上游 `scripts/scan.py` 扫 `user_profile / appdata / temp / downloads / program_files`。macOS 对应 `~ / ~/Library（Caches、Containers、Application Support、Developer）/ /private/var / /Applications`。回收站也不同：macOS 在 `~/.Trash`，Windows 在 `$Recycle.Bin` 下按用户 SID 分目录，号主实测过 C 盘 402,807 个对象、22.94 GiB 那种规模，Shell 一次性清空会跑到没结果，得改成分批加复核。
