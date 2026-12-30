# -*- coding: utf-8 -*-
"""用原版纸质年鉴模板生成 v4：完整 11 个章节 + 纯 CSS 滚动驱动动效（无 JS）。"""
import re, base64, io, os
from PIL import Image

SRC = '/tmp/orig_rendered.html'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'AI年度复盘_原版滚动动效_v4.html')

raw = open(SRC, encoding='utf-8').read()
styles = re.findall(r'<style[^>]*>(.*?)</style>', raw, re.S)
css = styles[1]  # 浅色纸质年鉴主题
body = re.search(r'<body[^>]*>(.*)</body>', raw, re.S).group(1)

# 去掉脚本、导航、开场遮罩、tooltip
body = re.sub(r'<script\b.*?</script>', '', body, flags=re.S)
body = re.sub(r'<header class="nav".*?</header>', '', body, flags=re.S)
body = re.sub(r'<div class="veil".*?</div>\s*</div>', '', body, count=1, flags=re.S)
body = re.sub(r'<div class="tip" id="tip"></div>', '', body)
body = re.sub(r'<div class="tip"[^>]*>.*?</div>', '', body, count=1, flags=re.S)

# 去掉 JS 添加的 .in 类，让 CSS 滚动动画接管
def strip_in(m):
    cls = [c for c in m.group(1).split() if c != 'in']
    return 'class="' + ' '.join(cls) + '"' if cls else ''
body = re.sub(r'class="([^"]*)"', lambda m: strip_in(m) if ' in' in (' '+m.group(1)+' ') else m.group(0), body)

# 单文件里没有 detail.html / prompts.html，改成静态信息
body = re.sub(r'href="(?:detail\.html[^"]*|prompts\.html)"', 'data-link=""', body)
body = body.replace(
    '按「我的提问」次数呈现。点击任意卡片，进入该平台按原生界面复刻的会话记录。',
    '按「我的提问」次数呈现。八个平台，各管一段。')
body = body.replace(
    '按单场提问次数排序，点击任意一行直达对应平台的会话原文；下方看单场聊多深、单次说多长。',
    '按单场提问次数排序；下方看单场聊多深、单次说多长。')
body = body.replace(
    '按单场提问次数排序，点击可跳到对应平台的会话原文；开始日期为首条消息日期。',
    '按单场提问次数排序；开始日期为首条消息日期。')
body = body.replace(
    '查看全部 <b id="ctaTurns">19,236</b> 条提问 <span>↗</span>',
    '本地留存 <b id="ctaTurns">19,236</b> 条提问')
body = body.replace(
    '总览之外，所有提问与八端会话原文都可逐条检索、回看。',
    '总览之外，19,236 条提问与八端会话原文都完整留在本机。')
body = body.replace('查看全部 19,236 条提问（可检索）', '本机留存 19,236 条提问 · 3,043 场会话')
body = body.replace('打开提问检索 <i>↗</i>', '可在完整看板里逐条回看')
body = re.sub(r'<a class="arch-main"[^>]*>', '<div class="arch-main" style="cursor:default">', body)
# 配对关闭这个 div：arch-main 后面紧跟 </a> 的第一个
body = body.replace('</span>\n      </a>\n      <div class="arch-side"', '</span>\n      </div>\n      <div class="arch-side"', 1)
body = re.sub(r'<a class="alink"[^>]*>', '<span class="alink">', body)
body = body.replace('</a><a class="alink"', '</span><span class="alink"')
# 把 arch-side 里的 </a> 改成 </span>
idx = body.find('<div class="arch-side"')
if idx >= 0:
    end = body.find('</div>', idx)
    seg = body[idx:end].replace('</a>', '</span>')
    body = body[:idx] + seg + body[end:]

# 压缩图标：42 处 base64 缩到 80px PNG
cache = {}
def shrink(m):
    fmt, b64 = m.group(1), m.group(2)
    if b64 in cache: return cache[b64]
    im = Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGBA')
    im.thumbnail((80, 80), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
    uri = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    cache[b64] = uri
    return uri
body = re.sub(r'data:image/(png|jpeg|jpg|webp);base64,([A-Za-z0-9+/=]+)', shrink, body)

extra_css = r'''
/* ============================================================
   v4 · 滚动驱动（纯 CSS，无 JS）
   公众号正文会过滤 <style>/@keyframes，本文件用于完整原生体验
   ============================================================ */
.v4-progress{position:fixed;top:0;left:0;right:0;height:2px;background:var(--lime);transform-origin:0 50%;transform:scaleX(0);z-index:9999;pointer-events:none;opacity:0}
.v4-scrollhint{position:fixed;right:14px;bottom:14px;z-index:900;font:10px/1.4 var(--mono);letter-spacing:.14em;color:var(--mut);background:rgba(243,239,229,.86);border:1px solid var(--line);border-radius:999px;padding:7px 11px;backdrop-filter:blur(8px);opacity:0}
@supports ((animation-timeline: view()) and (animation-range: entry 0% cover 100%)) {
  [data-reveal]{
    opacity:0;transform:translateY(30px);transition:none !important;
    animation:v4-reveal linear both;
    animation-timeline:view();
    animation-range:entry 0% cover 26%;
  }
  @keyframes v4-reveal{to{opacity:1;transform:none}}

  /* 条形图：滚动到本区时从 0 长到目标宽度 */
  .hbars{view-timeline-name:--hb;view-timeline-axis:block}
  .hbars .hbf{
    width:0;transition:none;
    animation:v4-hb linear both;animation-timeline:--hb;animation-range:entry 0% cover 35%;
  }
  @keyframes v4-hb{to{width:var(--w)}}

  /* 柱状图 */
  .vbars .vbtrack i{
    height:0;transition:none;
    animation:v4-vb linear both;animation-timeline:view();animation-range:entry 0% cover 22%;
  }
  @keyframes v4-vb{to{height:var(--h)}}

  /* 甘特图 */
  .gantt .gt-bar{
    transform:scaleX(0);transition:none;
    animation:v4-gt linear both;animation-timeline:view();animation-range:entry 0% cover 22%;
  }
  @keyframes v4-gt{to{transform:none}}

  /* 每日柱状图：容器在横向滚动区里，view() 时间轴不适用，直接显示，整卡做入场 */
  .daily .dcol{transform:none !important;opacity:1 !important;transition:none !important}
  .daily,.daily-x{min-width:1100px}
  .dcol{padding:0 .5px}
  .daily-wrap{position:relative}
  .daily-wrap::after{content:"左右滑动看全年";position:absolute;right:6px;top:-20px;font:10px var(--mono);letter-spacing:.08em;color:var(--mut)}
  .arch-side .alink{cursor:default}
  .arch-side .alink::after{content:"已归档";font-family:var(--mono);font-size:8.5px;letter-spacing:.1em;color:rgba(247,243,233,.32)}
  .arch-side .alink:hover{border-color:var(--line);color:rgba(247,243,233,.78);background:transparent}

  /* 日历 / 热力图 / 24h 柱 / 分时段条：单元格直接显示，整卡做入场 */
  .cal-card .cd,.hm-card .hc{opacity:1 !important;transform:none !important;transition:none !important}
  .hm-card .h24 i{height:var(--h) !important;transition:none !important}
  .hm-card .period-bar i{opacity:1 !important;transition:none !important}

  .v4-progress{opacity:1;animation:v4-prog linear both;animation-timeline:scroll(root block)}
  @keyframes v4-prog{to{transform:scaleX(1)}}
  .v4-scrollhint{opacity:1;animation:v4-hint linear both;animation-timeline:scroll(root block);animation-range:0px 620px}
  @keyframes v4-hint{0%{opacity:0}8%{opacity:1}72%{opacity:1}100%{opacity:0;visibility:hidden}}
}

@supports not ((animation-timeline: view()) and (animation-range: entry 0% cover 100%)) {
  [data-reveal]{opacity:1 !important;transform:none !important}
  .hbars .hbf{width:var(--w) !important}
  .vbars .vbtrack i{height:var(--h) !important}
  .gantt .gt-bar{transform:none !important}
  .daily .dcol{transform:none !important;opacity:1 !important}
  .cal-card .cd,.hm-card .hc{opacity:1 !important;transform:none !important}
  .hm-card .h24 i{height:var(--h) !important}
  .hm-card .period-bar i{opacity:1 !important}
}

@media (prefers-reduced-motion: reduce){
  [data-reveal]{opacity:1 !important;transform:none !important;animation:none !important}
  .hbars .hbf{width:var(--w) !important;animation:none !important}
  .vbars .vbtrack i{height:var(--h) !important;animation:none !important}
  .gantt .gt-bar{transform:none !important;animation:none !important}
  .daily .dcol{transform:none !important;opacity:1 !important;animation:none !important}
  .v4-progress,.v4-scrollhint{display:none}
}

/* 公众号里复制时不需要导航和固定元素 */
@media (max-width:480px){
  .hero{min-height:auto;padding-top:18px}
  .v4-scrollhint{display:none}
  .foot{margin-top:64px}
}
'''

html = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>2026 AI使用年度盘点（Mac+Windows）· 滚动动效版</title>'
        '<style>' + css + extra_css + '</style></head>'
        '<body class="light-theme">'
        '<div class="v4-progress"></div>'
        + body +
        '<div class="v4-scrollhint">向下滑动</div>'
        '</body></html>')
open(OUT, 'w', encoding='utf-8').write(html)
print('written', OUT, len(html), 'chars')
