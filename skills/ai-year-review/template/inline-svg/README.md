# 公众号内联 SVG 互动版（可选）

`build_inline_svg.py` 是 2026 年度复盘公众号版的生成器：读取看板 `data/stats.js`，输出 6 张内联 SVG 卡片（约 860×6890，78k 字符）。

约束与做法：

- 公众号正文不能运行 JS、外链 CSS、iframe；内联 SVG + SMIL 可以保留。
- 每张卡片末尾放一个透明 `rect` 作为触发器（`id="c1tap"`），所有动画用 `begin="c1tap.touchstart; c1tap.click+延迟"`，兼容手机触摸和桌面点击。
- 不用 scroll 事件：SMIL 没有滚动触发，`animation-timeline: view()` 在微信内核不可靠，所以改为“点一下播放一页”。
- 数字转轮用 `clipPath` 裁切 + 多列 `<text>` 纵向位移；`clipPath` 坐标要放在被裁剪组的局部坐标系里，否则不显示。
- 同目录的 `build_inline_svg.py` 顶部 `ROOT` / `OUT` 是作者本机路径，使用前改成你自己的看板目录和输出路径。

完整原理见 `docs/公众号内联SVG方案.md`。
