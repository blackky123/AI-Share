# -*- coding: utf-8 -*-
"""生成公众号内联互动版：6 个内联 SVG 卡片，全部用 SMIL 动效，无 JS / 无 style 标签 / 无外链。"""
import json, datetime, html, os

ROOT = '/Users/panshijie/Qoder/2026年终盘点/2026年度盘点_Mac+Windows整合报告'
OUT = '/Users/panshijie/WorkBuddy/公众号运营/02_创作/AI年度复盘_v3/AI年度复盘_公众号内联互动版_v3.html'
s = open(os.path.join(ROOT, 'data', 'stats.js'), encoding='utf-8').read()
J = json.loads(s.split('=', 1)[1].rstrip(';\n'))
E = J['extra']
BG = '#F3EFE5'; PANEL = '#FBFAF5'; INK = '#17181C'; TX2 = '#4D4B45'; MUT = '#8A8579'
RED = '#E8461F'; LINE = 'rgba(23,24,28,0.14)'
SANS = 'PingFang SC, Microsoft YaHei, sans-serif'
SERIF = 'Georgia, Times New Roman, serif'
MONO = 'SF Mono, Consolas, monospace'

def esc(t): return html.escape(str(t), quote=True)
def T(x, y, txt, fs=30, fill=INK, weight=400, anchor='start', font=SANS, opacity=None, extra=''):
    op = '' if opacity is None else f' opacity="{opacity}"'
    return (f'<text x="{x}" y="{y}" font-size="{fs}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" font-family="{font}"{op}{extra}>{esc(txt)}</text>')

def rect(x, y, w, h, fill, rx=0, stroke=None, sw=1, opacity=None, extra=''):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    op = f' opacity="{opacity}"' if opacity is not None else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{st}{op}{extra}/>'

def pulse_hint(x, y, txt, begin):
    return (f'<g><animate attributeName="opacity" values="1;0.35;1" dur="1.8s" repeatCount="indefinite"/>'
            f'<set attributeName="opacity" to="0" begin="{begin}"/>'
            + T(x, y, txt, 21, MUT, 400, 'middle', MONO) + '</g>')

def trigger(sid, h):
    return f'<rect id="{sid}" x="0" y="0" width="860" height="{h}" fill="transparent"/>'

def card(inner, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {h}" width="100%" '
            f'style="display:block;width:100%;height:auto" role="img">' + inner + '</svg>')

def clock_reel(x, baseline, number, fs, color, begin, dur=2.2):
    """数字滚动：每个数字一条 0-9 转轮，用 animateTransform 滚到目标位。"""
    cw = round(fs * 0.59); ch = round(fs * 1.06)
    out = []; cx = x; uniq = str(abs(hash((x, baseline, number, fs))))[-6:]
    n = 0
    for chx in number:
        if chx == ',':
            out.append(T(cx + cw * 0.04, baseline, ',', fs, color, 700, 'start', SERIF))
            cx += round(cw * 0.86); continue
        if chx == '.':
            out.append(T(cx + cw * 0.18, baseline, '.', fs, color, 700, 'start', SERIF))
            cx += round(cw * 0.50); continue
        d = int(chx); n += 1
        cid = f'rc{uniq}{n}'
        out.append(f'<clipPath id="{cid}"><rect x="{-cw/2}" y="{baseline - ch}" width="{cw}" height="{ch}"/></clipPath>')
        out.append(f'<g transform="translate({cx},0)" clip-path="url(#{cid})"><g>')
        out.append(f'<animateTransform attributeName="transform" type="translate" '
                   f'values="0,0;0,{-20*ch};0,{-(20+d)*ch}" keyTimes="0;0.72;1" '
                   f'calcMode="spline" keySplines="0.25 0.1 0.25 1;0.16 1 0.3 1" '
                   f'dur="{dur}s" begin="{begin}" fill="freeze"/>')
        for i in range(20 + d + 1):
            out.append(T(0, baseline - ch + round(ch * 0.80) + i * ch, str(i % 10), fs, color, 700, 'middle', SERIF).replace('<text ', f'<text x="0" ', 1) if False else
                       f'<text x="0" y="{baseline - ch + round(ch*0.80) + i*ch}" font-size="{fs}" fill="{color}" font-weight="700" text-anchor="middle" font-family="{SERIF}">{i%10}</text>')
        out.append('</g></g>')
        cx += cw
    return ''.join(out), cx - x

# ---------------- Card 1: cover ----------------
h1 = 1080
c1 = []
c1.append(rect(0, 0, 860, h1, '#141416'))
c1.append('<defs><radialGradient id="cg" cx="80%" cy="10%" r="70%"><stop offset="0" stop-color="#E8461F" stop-opacity="0.55"/><stop offset="1" stop-color="#E8461F" stop-opacity="0"/></radialGradient></defs>')
c1.append(rect(0, 0, 860, h1, 'url(#cg)'))
for gx in range(0, 861, 96):
    c1.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="{h1}" stroke="#FFFFFF" stroke-opacity="0.045"/>')
for gy in range(0, h1 + 1, 96):
    c1.append(f'<line x1="0" y1="{gy}" x2="860" y2="{gy}" stroke="#FFFFFF" stroke-opacity="0.045"/>')
c1.append(T(56, 78, 'VOL. 01 / ANNUAL AI REVIEW', 21, '#9C978C', 500, 'start', MONO))
c1.append(T(804, 78, '2026.01.22 — 12.29', 21, '#9C978C', 500, 'end', MONO))
c1.append(T(52, 262, 'AI 年度', 116, '#F3EFE5', 800))
c1.append(T(52, 388, '使用复盘', 116, '#F0562A', 800))
c1.append(T(56, 466, '这份模板，直接拿去抄', 50, '#EDE8DC', 600))
c1.append(T(56, 535, '8 个 AI，342 天。把散落在各个平台里的', 30, '#BDB7AA'))
c1.append(T(56, 582, '聊天记录，做成一本能翻的账。', 30, '#BDB7AA'))
stats1 = []
stats1.append('<animate attributeName="opacity" from="0" to="1" dur="0.9s" begin="c1tap.click+0.6s" fill="freeze"/>')
stats1.append(f'<line x1="56" y1="660" x2="804" y2="660" stroke="#F3EFE5" stroke-opacity="0.18"/>')
for x, num, lab in [(56, '8', '个 AI 平台'), (286, '342', '天使用跨度'), (540, '19,236', '次真实提问')]:
    stats1.append(T(x, 748, num, 70, '#F0562A', 700, 'start', SERIF, extra=' font-style="italic"'))
    stats1.append(T(x, 790, lab, 23, '#9C978C'))
c1.append('<g opacity="0">' + ''.join(stats1) + '</g>')
c1.append(pulse_hint(430, 930, '轻点这一页，翻开 2026', 'c1tap.click'))
c1.append(T(430, 1010, '全文动效无需联网，点一下播放一页', 19, '#6F6A5F', 400, 'middle', MONO))
c1.append(trigger('c1tap', h1))
cards = [card(''.join(c1), h1)]

# ---------------- Card 2: overview ----------------
h2 = 1290
c = []
c.append(rect(0, 0, 860, h2, BG))
c.append(T(52, 82, '01 / 先看总账', 22, RED, 600, 'start', MONO))
c.append(T(52, 168, '一年，', 74, INK, 800))
c.append(T(52, 252, '我点了多少次发送？', 68, INK, 800))
c.append(T(52, 312, '不是估算。是 3,043 场真实会话，一天一天攒出来的。', 31, TX2))
# dark hero
c.append(rect(48, 356, 764, 356, '#17181C', 28))
c.append(f'<circle cx="84" cy="404" r="6" fill="{RED}"/>')
c.append(T(100, 412, '我的提问 · MY QUESTIONS', 22, '#F0562A', 600, 'start', MONO))
reel, rw = clock_reel(150, 620, '19,236', 116, '#F0562A', 'c2tap.click+0.35s', 2.4)
c.append(reel)
c.append(T(150 + rw + 18, 620, '次', 34, '#F3EFE5', 500))
c.append(T(96, 668, '每问一次算一次，含追问、插话与纠正', 22, '#9A9488'))
# sparkline (342 days)
daily = J.get('daily', {})
start = datetime.date(2026, 1, 22); end = datetime.date(2026, 12, 29)
days = [start + datetime.timedelta(days=i) for i in range((end - start).days + 1)]
vals = [sum((daily.get(d.isoformat()) or {}).values()) for d in days]
mx = max(vals) or 1
pts = []
for i, v in enumerate(vals):
    px = 96 + i * (668 / max(1, len(vals) - 1))
    py = 700 - 42 * (v / mx)
    pts.append(f'{px:.1f},{py:.1f}')
c.append('<clipPath id="sparkclip"><rect x="92" y="650" width="0" height="60"><animate attributeName="width" from="0" to="684" dur="1.6s" begin="c2tap.click+1.1s" fill="freeze" calcMode="spline" keySplines="0.16 1 0.3 1"/></rect></clipPath>')
c.append(f'<polyline clip-path="url(#sparkclip)" points="{" ".join(pts)}" fill="none" stroke="#F0562A" stroke-width="2.4" stroke-linejoin="round"/>')
# KPI cards
kpis = [('3,043', '场', '会话总数'), ('529.8', '万字', '我的输入'), ('1,338.7', '小时', '有效对话'), ('265', '天', '活跃天数')]
for i, (num, unit, lab) in enumerate(kpis):
    col = i % 2; row = i // 2
    x = 48 + col * 388; y = 748 + row * 150
    c.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.6s" begin="c2tap.click+{1.3 + i*0.18}s" fill="freeze"/>')
    c.append(f'<animateTransform attributeName="transform" type="translate" from="0,18" to="0,0" dur="0.7s" begin="c2tap.click+{1.3 + i*0.18}s" fill="freeze" calcMode="spline" keySplines="0.16 1 0.3 1"/>')
    c.append(rect(x, y, 376, 134, PANEL, 18, LINE))
    c.append(T(x + 26, y + 38, lab, 20, MUT))
    c.append(T(x + 26, y + 98, num, 50, INK, 700, 'start', SERIF))
    c.append(T(x + 26 + len(num) * 28 + 8, y + 98, unit, 20, MUT))
    c.append('</g>')
c.append('<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.7s" begin="c2tap.click+2.1s" fill="freeze"/>')
c.append(T(52, 1112, '529.8 万字，约等于 7.3 部《红楼梦》。', 28, TX2))
c.append(T(52, 1156, '1,338.7 小时，约等于 669 部两小时的电影。', 28, TX2))
c.append('</g>')
c.append(pulse_hint(430, 1222, '轻点这一页，让数字跑起来', 'c2tap.click'))
c.append(trigger('c2tap', h2))
cards.append(card(''.join(c), h2))

# ---------------- Card 3: platforms ----------------
h3 = 1140
c = []
c.append(rect(0, 0, 860, h3, BG))
c.append(T(52, 78, '02 / 八个 AI，各有各的用法', 22, RED, 600, 'start', MONO))
c.append(T(52, 162, '没有哪个 AI，', 68, INK, 800))
c.append(T(52, 242, '承包我的一年。', 68, INK, 800))
c.append(T(52, 300, '写东西找豆包，干活靠 WorkBuddy，想问题找 DeepSeek。', 28, TX2))
plats = [
    ('WorkBuddy', 'W', '#12A17A', 13224, 1846, 100),
    ('豆包', '豆', '#3D6BFF', 1840, 443, 13.9),
    ('Qoder', 'Q', '#7C6CFF', 1791, 295, 13.5),
    ('DeepSeek', 'D', '#4D6BFE', 1378, 319, 10.4),
    ('Codex', 'C', '#17181C', 455, 18, 3.4),
    ('千问办公', '千', '#2F9E44', 373, 66, 2.8),
    ('商汤小浣熊', '浣', '#FF7A1A', 145, 39, 1.1),
    ('Hermes', 'H', '#2ECC71', 30, 17, 0.3),
]
y0 = 350
for i, (name, ch, col, turns, sess, pct) in enumerate(plats):
    y = y0 + i * 88
    c.append(f'<line x1="52" y1="{y}" x2="808" y2="{y}" stroke="{INK}" stroke-opacity="0.10"/>')
    c.append(rect(52, y + 20, 44, 44, col, 12))
    c.append(T(74, y + 51, ch, 22, '#FFFFFF', 700, 'middle'))
    c.append(T(110, y + 44, name, 26, INK, 700))
    c.append(T(110, y + 68, f'{sess:,} 场会话', 17, MUT))
    c.append(rect(270, y + 34, 380, 12, '#E6E0D2', 6))
    w = max(2, round(380 * pct / 100))
    c.append(f'<rect x="270" y="{y+34}" width="0" height="12" rx="6" fill="{col}">'
             f'<animate attributeName="width" from="0" to="{w}" dur="1.1s" begin="c3tap.click+{0.15+i*0.1}s" fill="freeze" calcMode="spline" keySplines="0.16 1 0.3 1"/></rect>')
    c.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="c3tap.click+{0.75+i*0.1}s" fill="freeze"/>'
             + T(808, y + 47, f'{turns:,}', 30, INK, 700, 'end', SERIF) + T(808, y + 67, '次', 16, MUT, 400, 'end') + '</g>')
c.append(T(52, 1080, '按「我的提问」次数排。数据来自看板「八端拆解」。', 20, MUT))
c.append(pulse_hint(430, 1122, '轻点这一页，看八端排行', 'c3tap.click'))
c.append(trigger('c3tap', h3))
cards.append(card(''.join(c), h3))

# ---------------- Card 4: rhythm ----------------
h4 = 1260
c = []
c.append(rect(0, 0, 860, h4, BG))
c.append(T(52, 78, '03 / 时间都去哪了', 22, RED, 600, 'start', MONO))
c.append(T(52, 162, '下午三点，', 68, INK, 800))
c.append(T(52, 242, '是我的高峰。', 68, INK, 800))
c.append(T(52, 300, '52% 的提问发生在下午。最密一格是', 28, TX2))
c.append(T(52, 340, '周五 15:00 到 15:59，384 次。', 28, TX2))
# heatmap card
c.append(rect(48, 376, 764, 400, PANEL, 22, LINE))
c.append(T(76, 424, '星期 × 小时 · 提问热力', 24, INK, 700))
hw = E.get('hourWd', [])
mxv = max(max(r) for r in hw) or 1
palette = ['#F3E6DA', '#F8D8C2', '#F6B48F', '#F28B5E', '#E95322', '#C93A15', '#9E2A0E']
def heat_color(v):
    if v <= 0: return '#EAE4D7'
    idx = min(len(palette) - 1, max(0, int(v / mxv * (len(palette) - 1) + 0.35)))
    return palette[idx]
hx, hy, cw, cg = 144, 448, 21, 4
c.append('<clipPath id="heatclip"><rect x="140" y="442" width="634" height="0"><animate attributeName="height" from="0" to="200" dur="1.5s" begin="c4tap.click+0.2s" fill="freeze" calcMode="spline" keySplines="0.16 1 0.3 1"/></rect></clipPath>')
c.append('<g clip-path="url(#heatclip)">')
for r in range(7):
    for hh in range(24):
        v = hw[r][hh]
        c.append(rect(hx + hh * (cw + cg), hy + r * (cw + cg), cw, cw, heat_color(v), 5))
c.append('</g>')
for r, lab in enumerate(['周一', '周二', '周三', '周四', '周五', '周六', '周日']):
    c.append(T(132, hy + r * (cw + cg) + 16, lab, 15, TX2, 400, 'end'))
for hh in range(24):
    if hh % 2 == 0:
        c.append(T(hx + hh * (cw + cg) + cw / 2, hy + 7 * (cw + cg) + 12, str(hh), 11, MUT, 400, 'middle', MONO))
# legend
c.append(T(76, 748, '少', 15, MUT))
for i, col in enumerate(['#EAE4D7', '#F3E6DA', '#F6B48F', '#F28B5E', '#E95322', '#9E2A0E']):
    c.append(rect(104 + i * 22, 736, 16, 16, col, 4))
c.append(T(244, 748, '多', 15, MUT))
# tools card
c.append(rect(48, 820, 764, 190, '#17181C', 22))
c.append(T(76, 866, 'AND WHAT I DID', 18, '#9C978C', 500, 'start', MONO))
c.append(T(76, 914, '208,822 次工具调用，181 种工具。', 30, '#F3EFE5', 700))
c.append(T(76, 954, '最常用：Bash 79,420 · Edit 29,244 · Read 27,333', 23, '#BDB7AA'))
c.append(f'<rect x="76" y="974" width="0" height="8" rx="4" fill="#F0562A"><animate attributeName="width" from="0" to="708" dur="1.2s" begin="c4tap.click+1.3s" fill="freeze" calcMode="spline" keySplines="0.16 1 0.3 1"/></rect>')
c.append(T(52, 1072, '深夜 0 点到 6 点，只有 135 次。', 26, TX2))
c.append(T(52, 1116, '周末只占 13%，2,526 次。', 26, TX2))
c.append(pulse_hint(430, 1212, '轻点这一页，点亮热力图', 'c4tap.click'))
c.append(trigger('c4tap', h4))
cards.append(card(''.join(c), h4))

# ---------------- Card 5: focus ----------------
h5 = 1080
c = []
c.append(rect(0, 0, 860, h5, BG))
c.append(T(52, 78, '04 / 力气花在了哪', 22, RED, 600, 'start', MONO))
c.append(T(52, 162, '聊得最多的，', 68, INK, 800))
c.append(T(52, 242, '不是闲天。', 68, INK, 800))
c.append(T(52, 300, '377 个项目分组，排在前面的，都是这一年真正在做的事。', 27, TX2))
projects = [('DeepSeek 对话', 1378, '#4D6BFE'), ('DOU AI 视频工作台', 1227, '#12A17A'), ('未分组', 877, '#4D6BFE'), ('企微客户 AI 辅助', 855, '#12A17A'), ('舆情监控', 720, '#12A17A')]
y0 = 344
for i, (name, val, col) in enumerate(projects):
    y = y0 + i * 64
    c.append(T(52, y + 34, name, 25, INK, 600))
    c.append(rect(300, y + 18, 400, 12, '#E6E0D2', 6))
    w = round(400 * val / 1378)
    c.append(f'<rect x="300" y="{y+18}" width="0" height="12" rx="6" fill="{col}">'
             f'<animate attributeName="width" from="0" to="{w}" dur="1s" begin="c5tap.click+{0.1+i*0.1}s" fill="freeze" calcMode="spline" keySplines="0.16 1 0.3 1"/></rect>')
    c.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="c5tap.click+{0.65+i*0.1}s" fill="freeze"/>'
             + T(806, y + 37, f'{val:,}', 28, INK, 700, 'end', SERIF) + '</g>')
# deep sessions card
c.append('<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.7s" begin="c5tap.click+1.2s" fill="freeze"/>')
c.append(rect(48, 684, 764, 244, PANEL, 22, LINE))
c.append(T(76, 730, '聊得最深的 3 场', 23, INK, 700))
rows = [('01', '小黑斯基 · dot 助手', '376 问', 'Codex'), ('02', '舆情监测工具开发', '259 问', 'WorkBuddy'), ('03', '招商全景蓝图', '141 问', 'WorkBuddy')]
for i, (ordn, title, q, plat) in enumerate(rows):
    yy = 786 + i * 50
    c.append(T(76, yy, ordn, 28, RED, 700, 'start', SERIF, extra=' font-style="italic"'))
    c.append(T(124, yy, title, 21, INK, 600))
    c.append(T(540, yy, plat, 17, MUT))
    c.append(T(806, yy, q, 24, RED, 700, 'end', SERIF))
    if i < 2:
        c.append(f'<line x1="76" y1="{yy+16}" x2="784" y2="{yy+16}" stroke="{INK}" stroke-opacity="0.08"/>')
c.append('</g>')
c.append('<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.7s" begin="c5tap.click+1.7s" fill="freeze"/>')
c.append(T(52, 986, '它也把各平台历史会话都留了下来。', 26, TX2))
c.append(T(52, 1024, '后面想复盘哪一场，翻回去就能看。', 26, TX2))
c.append('</g>')
c.append(pulse_hint(430, 1068, '轻点这一页，看精力去向', 'c5tap.click'))
c.append(trigger('c5tap', h5))
cards.append(card(''.join(c), h5))

# ---------------- Card 6: method + ending ----------------
h6 = 1040
c = []
c.append(rect(0, 0, 860, h6, '#141416'))
c.append(T(52, 78, '05 / 你也可以做一份', 22, '#F0562A', 600, 'start', MONO))
c.append(T(52, 162, '不用会写代码。', 66, '#F3EFE5', 800))
c.append(T(52, 240, '让 AI 自己做。', 66, '#F3EFE5', 800))
c.append(T(52, 296, '整套方法放进仓库。一句提示词，一份步骤，一套模板。', 26, '#BDB7AA'))
c.append(rect(48, 330, 764, 300, '#1E1F23', 22, '#3A3A3D'))
c.append(T(76, 378, '2026.12.27 / 我对 DeepSeek 说的原话', 19, '#9C978C', 400, 'start', MONO))
quote = ['我已经在Chrome里面打开了登录好的deepseek，',
         '你能不能用computer use 帮我把我账号里',
         'deepseek所以的会话和记录按照现有结构，',
         '全量采集下来，做在一个本地的HTML里面，',
         '我要做年度盘点，模拟deepseek真实的界面',
         '帮我复刻下来']
for i, line in enumerate(quote):
    c.append(T(76, 424 + i * 34, line, 23, '#EDE8DC'))
c.append(T(52, 690, '完整方法，都在这里。', 40, '#F3EFE5', 800))
c.append(T(52, 738, '一句提示词 / 一份步骤 / 一套模板 / 我当时的原话', 24, '#BDB7AA'))
c.append(T(52, 798, 'GitHub', 18, '#8F8A7F', 500, 'start', MONO))
c.append(T(142, 798, 'github.com/blackky123/AI-Share', 22, '#F3EFE5', 500, 'start', MONO))
c.append(T(52, 834, 'Gitee', 18, '#8F8A7F', 500, 'start', MONO))
c.append(T(142, 834, 'gitee.com/jay-black/ai-share', 22, '#F3EFE5', 500, 'start', MONO))
c.append(T(52, 872, '打开后看：skills/ai-year-review', 21, '#9C978C'))
c.append(T(52, 906, '仓库里只有模板和方法，没有我的会话内容。', 21, '#9C978C'))
c.append(T(52, 976, '过年了。给自己做一份 AI 年度复盘。', 28, '#F3EFE5', 600))
c.append(T(52, 1014, '明年，从看清自己开始。', 21, '#8F8A7F'))
c.append(trigger('c6tap', h6))
cards.append(card(''.join(c), h6))

body = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>AI 年度使用复盘 · 公众号内联互动版</title></head>'
        '<body style="margin:0;padding:0;background:#F3EFE5">'
        '<div style="max-width:860px;margin:0 auto;font-size:0;line-height:0">'
        + ''.join(cards) + '</div></body></html>')
for i in range(1, 7):
    body = body.replace(f'begin="c{i}tap.click', f'begin="c{i}tap.touchstart; c{i}tap.click')
open(OUT, 'w', encoding='utf-8').write(body)
print('written', OUT, len(body), 'chars')
print('svg cards', len(cards), 'sizes', [h1,h2,h3,h4,h5,h6])