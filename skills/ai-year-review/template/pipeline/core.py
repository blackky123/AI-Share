# -*- coding: utf-8 -*-
"""Windows 端六平台会话采集：通用清洗、归一化与输出。

统一 schema：
  session = {id, agent, title, group, cwd, model, start, end, startTs, endTs,
             turns, userChars, aiChars, aiMsgs, tools, thinks, msgs}
  msgs[i] = {r:'u'|'a'|'x', ts, parts:[...]} 或 {r:'x', t, ts}
  parts:
    {t:'text', c}                正文
    {t:'think', c}               思考 / 推理过程
    {t:'tool', n, a, r, st}      工具调用（n 名称，a 入参摘要，r 结果，st: ok/err）
    {t:'err', c}                 错误提示
"""
import json, os, re, datetime

MAX_A = 300      # 工具入参截断
MAX_R = 600      # 工具结果截断
MAX_THINK = 1500  # 思考块截断


def trunc(s, n):
    s = str(s or '')
    return s if len(s) <= n else s[:n] + ' …'


def clean(s):
    if not s:
        return ''
    s = s.replace('\r\n', '\n')
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()


CONTEXT_TAGS = ('<cb_summary>', '<conversation_history_summary>', 'Base directory for this skill')


def classify_user(text):
    """返回 (kind, text)。kind: 'u' 用户真实输入 / 'x' 平台注入的上下文。"""
    t = text or ''
    stripped = t.strip()
    if stripped.startswith('<system-reminder>'):
        m = re.search(r"The user's original query was:\s*([\s\S]*)", t)
        if m:
            q = re.sub(r'<agent-hint>[\s\S]*?</agent-hint>', '', m.group(1))
            q = re.sub(r'<[a-z_-]+>[\s\S]*?</[a-z_-]+>', '', q)
            q = re.sub(r'</?system-reminder>', '', q)
            if clean(q):
                return 'u', clean(q)
        return 'x', clean(re.sub(r'</?system-reminder>', '', t))
    if stripped.startswith(CONTEXT_TAGS):
        return 'x', t
    return 'u', t


def strip_injected(text):
    """WorkBuddy：抽 <user_query>，否则剥掉各类注入块。"""
    qs = re.findall(r'<user_query>(.*?)</user_query>', text, re.S)
    if qs:
        return clean('\n\n'.join(qs))
    t = re.sub(r'<system-reminder[^>]*>.*?</system-reminder>', '', text, flags=re.S)
    t = re.sub(r'<[a-z_]+-context>.*?</[a-z_]+-context>', '', t, flags=re.S)
    t = re.sub(r'<identity_context>.*?</identity_context>', '', t, flags=re.S)
    t = re.sub(r'<task-notification>[\s\S]*?</task-notification>', '', t, flags=re.S)
    return clean(t)


def first_line_title(s, n=30):
    s = (s or '').strip()
    if not s:
        return ''
    junk = lambda x: (not x) or len(x) <= 2 or bool(re.fullmatch(r'[\.\-—_·。，,：:\s]+', x))
    line = next((x.strip() for x in s.split('\n') if not junk(x.strip())), '')
    if not line:
        line = ' '.join(s.split())
    m = (re.match(r'^[A-Za-z]:[\\/].*[\\/]([^\\/]+)[\\/]?$', line)
         or re.match(r'^/.*/([^/]+)$', line))
    if m and len(line) > 36:
        line = m.group(1)
    return line.strip()[:n]


def group_from_path(p):
    p = (p or '').replace('/', '\\').rstrip('\\')
    segs = [s for s in p.split('\\') if s]
    if len(segs) >= 2 and segs[-2].lower() == 'spaces':
        return 'WorkBuddy 空间 · ' + segs[-1]
    if len(segs) >= 2 and segs[-2].lower() == 'workbuddy':
        return 'WorkBuddy · ' + segs[-1]
    return segs[-1] if segs else '其他'


def iso(ms):
    if not ms:
        return ''
    try:
        return datetime.datetime.fromtimestamp(ms / 1000).strftime('%Y-%m-%d %H:%M')
    except Exception:
        return ''


def _msg_text(m):
    if m.get('r') == 'x':
        return m.get('t') or ''
    return ''.join(p.get('c', '') for p in m.get('parts', []) if isinstance(p, dict) and p.get('t') == 'text')


def stat_of(msgs):
    users = [m for m in msgs if m['r'] == 'u']
    ais = [m for m in msgs if m['r'] == 'a']
    tools = sum(1 for m in ais for p in m.get('parts', []) if p.get('t') == 'tool')
    thinks = sum(1 for m in ais for p in m.get('parts', []) if p.get('t') == 'think')
    return {
        'turns': len(users),
        'userChars': sum(len(_msg_text(m)) for m in users),
        'aiChars': sum(len(_msg_text(m)) for m in ais),
        'aiMsgs': len(ais),
        'tools': tools,
        'thinks': thinks,
    }


def make_session(agent, sid, title, group, cwd, msgs, first_ts, last_ts, model=''):
    return {
        'id': sid, 'agent': agent,
        'title': clean(title) or '(无标题)',
        'group': group or '未分组',
        'cwd': cwd or '',
        'model': model or '',
        'start': iso(first_ts), 'end': iso(last_ts),
        'startTs': int(first_ts or 0), 'endTs': int(last_ts or 0),
        'msgs': msgs,
        **stat_of(msgs),
    }


def write_agent_js(out_dir, key, sessions):
    p = os.path.join(out_dir, key + '.js')
    with open(p, 'w', encoding='utf-8') as fh:
        fh.write('window.AGENT_DATA=window.AGENT_DATA||{};window.AGENT_DATA["%s"]=' % key)
        json.dump(sessions, fh, ensure_ascii=False, separators=(',', ':'))
        fh.write(';\n')
    return p
