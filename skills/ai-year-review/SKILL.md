---
name: ai-year-review
description: 把多个 AI 客户端与 Agent 的本地/云端会话记录汇总成一份离线年度使用盘点看板。用户要做“AI 年度盘点 / 我今年用 AI 用了多少 / 把各平台会话合并成报告”时使用。
---

# AI 年度使用盘点

先读本目录的 `README.md` 和 `SOP.md`，再动手。

## 流程

1. 按 `SOP.md` 第 0 节，先盘点用户电脑上有哪些 AI 客户端和 Agent，分清本地直读、SQLite 只读、登录态云端导出三类数据源。
2. 只读采集，按 `SOP.md` 第 2 节归一化会话结构，剔除平台注入、按会话 ID 去重、按年份过滤。
3. 用 `instantiate.py` 从 `template/` 创建项目，改 `agents.json` 与 `adapters/`，跑 `pipeline/run_all.py`。
4. 自检数字与隐私，用 `embed.py` 生成单文件首页。
5. 涉及云端导出时，提示词见 `prompts/`，接口细节见 `SOP.md` 第 1 节第三类。

## 红线

- 原始文件只读，不上传，不把含真实会话的 `data/` 推到公开仓库。
- 会改版的云端接口不要硬编码，先看浏览器 Network。
- 报告页脚必须写明数据来源、时间范围、去重数量、统计口径。
