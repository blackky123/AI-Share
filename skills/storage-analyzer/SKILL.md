---
name: storage-analyzer
description: >
  macOS/Windows 只读存储分析助手。扫描整机磁盘占用，找出占空间大户，
  把每一项分成 🟢可自动清理 / 🟡需人工判断 / 🔴谨慎清理 三级并给出可执行处置方案，
  生成交互式 HTML 报告。触发词：存储分析、磁盘满了、C盘满了、空间不够、
  清理空间、清理磁盘、占空间、帮我看看存储、storage analysis、disk cleanup。
compatibility:
  requires:
    - Python 3（Windows 需先安装）
    - 来源：卡兹克/khazix-skills
  platforms:
    - macOS（完整验证）
    - Windows（代码已写，首次需核对路径）
---

# Storage Analyzer

对系统做只读存储分析，产出交互式 HTML 报告。流程：扫描 → 分析分级 → 生成网页 → 打开。

## 铁律

- **全程只读**：只能跑扫描/统计/列目录/读元信息
- **删除命令只展示不执行**
- **估算标注清楚**

## 执行流程

### Step 1 扫描（只读）

使用 skill 自带的 `scripts/scan.py`（均在 khazix-skills/storage-analyzer 仓库中）：

```bash
python3 scripts/scan.py > /tmp/storage_scan.json
```

`scan.py` 自动识别系统：
- **macOS**：扫 home、library、caches、containers 等
- **Windows**：扫 user_profile、appdata、temp、downloads、program_files 等

### Step 2 分析与分级

读取扫描结果后：

1. **挑 Top 5** 占用大户
2. **识别神秘大目录**：UUID 命名的 Container 等
3. **三级分类**：

🟢 **可自动清理**：纯缓存、临时文件、安装包残留
🟡 **需人工判断**：含用户数据（离线视频、文档、聊天记录）
🔴 **谨慎清理**：系统文件、运行中的应用数据

### Step 3 生成报告

```bash
python3 scripts/server.py /tmp/storage_analysis.json  # 交互式网页
```

或

```bash
python3 scripts/build_report.py /tmp/storage_analysis.json ~/Desktop/storage-report.html
```

报告阅读流：磁盘总览 → 占用排行 Top5 → 执行建议 → 🟢🟡🔴 三级可折叠卡片 → 长期优化建议。

## 长期优化建议

- 定期清理：浏览器缓存、开发缓存
- 大文件归档到外置盘/NAS
- macOS：系统设置 → 通用 → 储存空间

---
*来源：https://github.com/KKKKhazix/khazix-skills/tree/main/storage-analyzer*
*注意：完整功能需要从 GitHub 克隆 scripts/ 目录到本 skill 目录下*
