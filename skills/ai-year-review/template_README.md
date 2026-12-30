# AI 年度盘点看板 · 纸质年鉴模板 v1.0

> 固化自 2026-12-29《2026 AI使用年度盘点（Windows）》浅色纸质年鉴版（含 2026-12-29 的单行章节标题与首屏大标题改版）。
> 适用场景：对本机多个桌面 AI Agent 的本地会话做只读年度盘点，产出「纸质年鉴风总览首页 + 原生界面复刻详情页 + 全量提问检索页」离线 HTML。
> 与经典浅色模板（Agent会话盘点看板_标准模板）并行：本模板主视觉为暖米白纸感 + 墨黑 + 朱红，强调编辑部年鉴感。

## 一、包结构

```
AI年度盘点看板_纸质年鉴模板/
├─ instantiate.py              # 一键实例化：复制模板、填充占位符、可选复用已有 data
├─ embed.py                    # 把首页打成单文件「全嵌版」HTML（CSS/JS/图标全部内联）
├─ README.md                   # 本文件
└─ template/
   ├─ index.html               # 纸质年鉴风首页（占位符见下表）
   ├─ detail.html              # 会话详情：按平台切换原生界面皮肤
   ├─ prompts.html             # 全量「我的提问」检索
   ├─ assets/
   │  ├─ home.css              # 首页基础样式（含深色年鉴变量与结构）
   │  ├─ home-light.css        # 浅色纸质主题覆盖（本模板核心样式）
   │  ├─ home.js               # 首页渲染、图表、动效与主题色板
   │  ├─ style.css             # 详情/检索页样式
   │  ├─ agents.example.js     # 平台配置示例
   │  └─ *.png                 # 六个平台官方图标
   ├─ pipeline/                # 采集与统计脚本（纯标准库）
   └─ data/README.md           # 数据目录说明（运行管线后生成数据）
```

## 二、模板占位符（index.html）

| 占位符 | 默认值 | 说明 |
|---|---|---|
| `{{TITLE}}` | `2026 AI使用年度盘点（Windows）` | 页面标题 / 导航品牌 |
| `{{SUBTITLE}}` | `纸质年鉴版 · 多 Agent 会话全景` | `<title>` 副标题 |
| `{{TITLE_EN}}` | `ANNUAL AI USAGE REPORT` | 英文刊头（导航 / 开场幕 / 页脚） |
| `{{YEAR}}` | `2026` | 首屏年份、水印、题头 |
| `{{EDITION}}` | `Windows` | 设备/系统版本标识 |
| `{{AGENT_NAV}}` | `六端` | 导航与文案中的平台称谓 |
| `{{AGENT_KICKER}}` | `SIX AGENTS` | 02 章节英文小标 |
| `{{PLATFORM_COUNT_CN}}` | `六` | 中文平台数量（“六个 Agent”“六个平台”） |
| `{{SPAN_DAYS_CN}}` | `七十三` | 中文跨度天数 |

其余数字（提问数、会话数、字数、天数、活跃日历等）全部由 `data/stats.js` + `assets/home.js` 动态渲染，无需手改。

## 三、视觉规范（纸质年鉴 · 浅色 Token）

- 底色 `#F3EFE5`，卡片 `#FBFAF5`，描边 `rgba(23,24,28,.11)`，主文字 `#17181C`，次文字 `#4D4B45`，弱文字 `#8A8579`。
- 主强调色：朱红 `#E8461F`（`--lime` 在浅色主题中映射到朱红）；图表色阶：日历/热力采用米色→暖橙→深赭 6/7 档，提问形态柱用朱红渐变，单次字数柱用靛蓝渐变。
- 明暗节奏：首屏特色 KPI、跑马灯、明细入口、页脚四处保持墨黑块，其余纸色浅底。
- 字体：数字与排名用 Georgia 斜体，中文用 Noto Sans SC / Microsoft YaHei UI，英文小标签用 Consolas。
- 版式要点：首屏大标题「2026 AI 使用 / 年度盘点」（“年度盘点”朱红加底划线），下接“向 6 个 AI，发问了”引导句与超大提问数；章节标题 `.ch-one` 单行不换行（02 多Agent使用，各有千秋 / 05 下午三点，是我的高峰。 / 06 拿什么干活，把力气花在哪。）。
- 响应式：1440 / 1320 / 1000 / 430 四档均需 0 报错、0 横向溢出；`prefers-reduced-motion` 降级。

## 四、复用流程

1. **实例化**：
   ```
   python instantiate.py "D:\盘点\我的新年度盘点" --year 2026 --edition Windows --agent-nav 五平台 --agent-kicker "FIVE AGENTS" --platform-count-cn 五 --span-days-cn 六十
   ```
   旧数据预览可加 `--data "…\旧看板\data"`。
2. **改平台配置**：编辑 `assets/agents.js` 与 `pipeline/agents.json`，更新图标；新增平台 = 新增一个 `pipeline/adapters/<key>.py` + 登记配置。
3. **跑管线**：`cd pipeline && python run_all.py`，生成 `data/*.js`、`data/stats.js`、`data/prompts.js`；核对口径（见技术方案）。
4. **改口径文案**：`assets/home.js` 末尾 `fps` 数组包含数据源路径、覆盖范围、离线说明，换机器/换平台时按实际改写。
5. **出单文件**：`python embed.py "<项目目录>" --input index.html --output "2026 AI使用年度盘点（Windows）_全嵌版.html"`。
6. **验收**：浏览器打开首页 → 控制台 0 报错 → 核对 KPI/六个平台卡/对照表/日历/热力/工具/深度/甘特 → 点卡片进详情 → 检索页可查 → 手机宽度无溢出。

## 五、数据契约（同经典模板）

- `assets/agents.js` → `window.AGENTS[]`：`key / name / short / desc / color / icon`
- `data/stats.js` → `window.STATS`：`agents / total / daily / extra`
- `data/<key>.js` → `window.AGENT_DATA[key]`
- `data/prompts.js` → `window.PROMPTS`

完整字段与统计口径见随包《2026AI使用年度盘点（Windows）_技术方案.md》。

## 六、版本记录

- v1.0（2026-12-29）：固化浅色纸质年鉴首页（含首屏大标题「2026 AI 使用年度盘点」、三个单行章节标题、顶栏品牌更名），附 instantiate.py / embed.py / 完整采集管线 / 详情与检索页。
