# macOS 侧的注意点与踩坑

这份是号主在自己那台 2018 款 256 GB 的 MacBook Pro 上真跑出来的，不是照抄上游文档。

## 只读体检的六条命令

```bash
df -k /System/Volumes/Data                       # 可用空间取 KB 再换算，别用 df -h 的目测值
du -sh ~/* ~/.[a-z]* 2>/dev/null | sort -h | tail -20   # 家目录一级大头（含隐藏目录）
du -sh ~/Library/Caches/* 2>/dev/null | sort -h | tail -10   # 缓存里到底谁最大
du -sh ~/Library/Developer 2>/dev/null           # 模拟器与旧 Xcode 常年的重灾区
tmutil listlocalsnapshots /                      # APFS 本地快照，只返回表头就是没有
du -sh ~/.Trash 2>/dev/null                      # 废纸篓
```

## 五个真实踩坑

1. **隐藏目录才是大头。** 图形界面看不到 `~/.workbuddy`、`~/.hermes` 这一类，实测它们比桌面加下载夹大一个数量级。
2. **缓存常常是长尾。** 我这台 4.3 GB 的 `~/Library/Caches`，最大单项只有 52 MB，逐个清是白费力气。先看最大项有多大，再决定要不要清。
3. **逻辑体积会骗人。** Chrome 的签名副本按 `du` 算 38.12 GiB，实测删掉两份，可用空间一次没动、一次负 2 MB。原因是 APFS 共享块，同一份数据被两处引用各自计数。**判回收量只认 `df` 差值。**
4. **废纸篓删了不等于空间回来。** macOS 删除默认进废纸篓，磁盘见底时这一步会让后续操作更危险。见底时直接删。
5. **被进程引用的目录不是残留。** 有份"看起来是垃圾"的副本，被一个跑了一天多的无头浏览器进程引用着。动手前先 `lsof` 或看进程列表。

## 报告生成脚本的口径

`scripts/build_report.py` 输出的是单文件 HTML，读法固定：磁盘总览 → 占用排行 → 执行建议 → 三档可折叠卡片 → 长期建议。

两点要求：估算一律给区间不给单点（共享块的存在让单点必然不准）；报告里必须写明哪些没验过，例如没做真机截图自检时，布局以真机打开为准。

## 与 Windows 侧的差异

上游 `scripts/scan.py` 扫的是 `user_profile / appdata / temp / downloads / program_files`。macOS 对应的是 `~ / ~/Library（Caches、Containers、Application Support、Developer）/ /private/var / /Applications`。回收站位置也不同，macOS 在 `~/.Trash`，Windows 在 `$Recycle.Bin` 下按用户 SID 分目录。
