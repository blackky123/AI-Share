# data/ 目录

此目录由采集管线生成，模板不内置真实会话数据。

在 `pipeline/` 目录运行 `python run_all.py` 后，会在此生成：

- `stats.js`：总览统计（首页图表数据源）
- `summary.json`：汇总摘要
- `<agent>.js`：各平台会话详情数据
- `prompts.js`：全量提问清单

也可用 `instantiate.py --data <已有项目/data>` 复用旧数据预览。
