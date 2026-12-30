# 公众号内联 SVG 互动方案（2026-12-30）

## 结论

微信公众号正文不支持 JavaScript、`<style>`、外链 CSS、iframe；`<details>` 会被清理，`:target` 不稳定。可用的原生交互是**内联 SVG + SMIL**（`<animate>` / `<animateTransform>` / `<set>`）。

因此把年度复盘看板改写成 6 张内联 SVG 卡片：封面、总账、八端、作息、精力、方法。每张卡片整屏可点，点一下播放本页动画。

## 能保留什么

- 数字滚动：`19,236` 用 5 列数字转轮，`<text>` 纵向排列 + `animateTransform` 位移，外层 `clipPath` 裁切。
- 条形增长：`<rect>` 的 `width` 从 0 动到目标值。
- 热力图展开：`clipPath` 的 `height` 从 0 动到全高。
- 折线出现：`clipPath` 的 `width` 从 0 动到全宽。
- 元素入场：`opacity` 0→1、`translate` 位移。

## 触发方式

每张卡片最后放一个透明覆盖层：

```html
<rect id="c1tap" x="0" y="0" width="860" height="1080" fill="transparent"/>
```

动画统一写成：

```html
<animate attributeName="opacity" from="0" to="1" dur="0.8s"
         begin="c1tap.touchstart; c1tap.click+0.2s" fill="freeze"/>
```

- 桌面浏览器点 `rect` 触发 `click`。
- 手机微信触摸触发 `touchstart`，同时保留 `click` 兜底。
- 不要只写 `begin="click"`，微信官方插件规范要求同时含 `touchstart` 和 `click`。

## 为什么不做“滑到哪动到哪”

- SMIL 没有滚动事件，无法监听 scroll。
- 纯 CSS 的 `animation-timeline: view()` 在 Chrome 115+ / iOS Safari 26+ 可用，但微信内置内核版本不确定，不能作为发布依赖。
- 所以公众号内改成“点一下播放一页”，这是当前可稳定落地的最接近原版的交互。

## 实测与坑

- Chrome 桌面：6 张卡片点击后动画全部生效。
- Chrome 移动模拟（390×844，触摸）：`touchstart` 能触发。
- `clipPath` 坐标：如果被裁剪的 `<g>` 先 `transform="translate(x,0)"`，裁剪矩形要用局部坐标（`x=-cw/2`），否则裁不到文字，数字整块消失。
- `<text>` 基线：数字转轮每格高度按 `font-size × 0.86` 左右排，转轮最终停在 `20+d` 格；停完后所有数字基线一致。
- 统计口径：`daily` 在 `stats.js` 顶层，不在 `extra` 里；取错会画出一条平线。
- 体积：6 张卡片约 78k 字符；公众号“新增草稿”API 限制 2 万字符，手动编辑器更适合整篇粘贴。发布前在手机微信预览里逐页点一遍。

## 发布路径

1. Chrome 打开 `AI年度复盘_公众号内联互动版_v3.html`。
2. 全选复制，粘贴到公众号编辑器；先存草稿，手机预览检查 6 张卡片和点击动效。
3. 如果编辑器把 SVG 吃成图片：用支持 SVG 源码的第三方编辑器（如 135 编辑器 SVG 模式）粘贴源码后再同步到公众号。
4. 如果想要原版滚动体验：文末“阅读原文”放完整 HTML；注意完整报告含真实会话，公开托管前必须脱敏或换合成数据。

## 源文件

- 生成器：`template/inline-svg/build_inline_svg.py`
- 数据：看板目录 `data/stats.js`
