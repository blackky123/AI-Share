# 原版年鉴模板 · 滚动驱动版（v4）

输入：看板 `2026 AI使用年度盘点（Mac+Windows）_全嵌版.html` 在 Chrome 里跑完 JS 后的渲染 DOM（`document.documentElement.outerHTML`）。
输出：单文件 HTML，保留原版 11 个章节与纸质年鉴排版，去掉全部 JS，用纯 CSS 滚动时间轴驱动动效。

做法：

1. 用 Chrome 打开原版，滚到底触发全部渲染，再取 `outerHTML` 落到 `/tmp/orig_rendered.html`。
2. `python3 build_v4.py` 生成 v4：取浅色主题 `<style>`，去掉脚本/导航/遮罩，压缩 base64 图标，追加滚动动画 CSS。
3. 动效：`animation-timeline: view()` 负责卡片入场、条形增长、柱状增长、甘特条；`animation-timeline: scroll(root block)` 负责顶部进度条与「向下滑动」提示淡出。

踩坑：

- `overflow:hidden` 的祖先会成为最近的 scrollport，导致 `view()` 时间轴失效；`.hbt` 里的条形要改用命名时间轴：`.hbars{view-timeline-name:--hb}` + `.hbf{animation-timeline:--hb}`。
- `width:0 !important` 会压过 CSS 动画，动画属性不能带 `!important`。
- 横向滚动容器（`.daily-scroll`）里的子元素不要用 `view()`，时间轴跟着横向容器不滚动；直接把柱子静态显示，整卡做入场。
- 原版 `.daily` 在 860 宽下 342 列被 padding 挤成 0 宽，需要把 `min-width` 提到 1100 并减小列 padding。
- 不含 `animation-timeline` 的浏览器走 `@supports not` 兜底，直接显示最终态。

公众号边界：微信正文会过滤 `<style>` 与 `@keyframes`，不能承载这套 CSS 滚动动画；公众号里唯一的「滑动转场」是 135 编辑器 SVG 布局的分屏图片切换，不是原生 HTML。完整滚动体验请用本文件（本地/网页/阅读原文）。
