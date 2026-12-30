# 脚本说明

## 已经能跑的

模板的管线在 `template/pipeline/`，纯 Python 标准库，入口是 `run_all.py`：

| 文件 | 作用 |
|---|---|
| `extract.py` | 按 `agents.json` 逐个平台跑适配器，产出 `data/<key>.js` |
| `build_stats.py` | 汇总跨平台指标，产出 `data/stats.js` |
| `build_prompts.py` | 生成全量提问检索数据 `data/prompts.js` |
| `export.py` | 导出每个平台的明细数据，供 `detail.html` 使用 |
| `core.py` | 清洗、注入过滤、统计、JSON 读写 |
| `adapters/workbuddy.py` | WorkBuddy JSONL |
| `adapters/doubao.py` | 豆包桌面端 Agent 轨迹 |
| `adapters/qwen.py` | 千问办公 SQLite |
| `adapters/qoder.py` | Qoder CN JSONL |
| `adapters/raccoon.py` | 商汤小浣熊 SQLite |
| `adapters/hermes.py` | Hermes SQLite |

根目录另外两个：

- `instantiate.py`：复制模板、替换标题/年份/平台数/跨度天数占位符
- `embed.py`：把首页 CSS/JS/图标全部内联，生成单文件 `全嵌版.html`

## 怎么加一个新平台

照着 `adapters/qoder.py` 写一个 `adapters/你的平台.py`，只做三件事：

1. 找到该平台本机的会话文件或数据库（只读）
2. 把每条消息转成 `{"r": "u"|"a", "ts": 毫秒, "parts": [{"t": "text", "c": "..."}]}`，工具用 `{"t": "tool", ...}`，思考用 `{"t": "think", "c": "..."}`
3. 调 `core.make_session(...)` 返回列表，函数名固定叫 `extract(cfg=None)`

然后在 `agents.json` 里登记一行，`python extract.py 你的平台` 单独验证。

## 云端导出的数据怎么接

DeepSeek 和豆包账号的数据先落成 JSON，在 `adapters/` 里加一个读取本地 JSON 的适配器（可以参考 `qoder.py` 的结构），把消息转成同样的 `parts` 格式返回即可。

这一步没有给出现成脚本，因为云端接口和登录态会变。做法见 `SOP.md` 第 1 节第三类，提示词见 `prompts/`。

## Codex（参考）

Codex 的本地记录在 `~/.codex/sessions/`，是 JSONL（部分 `.zst` 压缩）。要点：

- 从 `~/.codex/state_5.sqlite` 的 `threads` 表取标题、cwd、source
- 只保留 `type == "response_item"` 的记录
- 剔除 `Guardian review` 与 `L0–L4` 派单线程（没有真实用户提问）
- `reasoning` 转 `{"t":"think"}`，`function_call` / `custom_tool_call` / `web_search_call` 转 `{"t":"tool"}`
- 最后按 `core.make_session` 的结构返回

如果你不需要 Codex，跳过即可。
