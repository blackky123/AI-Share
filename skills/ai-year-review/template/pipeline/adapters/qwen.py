# -*- coding: utf-8 -*-
"""千问办公适配器：%APPDATA%/QwenWorkCN/data/agents.db（SQLite：chats + messages）

parts 类型：text / link / data-image / tool-Thinking / tool-*（带 input、result、state）/ error
"""
import os, ast, json, sqlite3
from core import make_session, trunc, clean, MAX_A, MAX_R, MAX_THINK


def default_db():
    return os.path.join(os.environ.get('APPDATA', ''), 'QwenWorkCN', 'data', 'agents.db')


def _pydict(s):
    if isinstance(s, (dict, list)):
        return s
    if not isinstance(s, str):
        return None
    t = s.strip()
    if not t:
        return None
    for fn in (json.loads, ast.literal_eval):
        try:
            return fn(t)
        except Exception:
            pass
    return None


def _arg_summary(inp):
    o = _pydict(inp)
    if isinstance(o, dict):
        for k in ('command', 'file_path', 'filepath', 'path', 'pattern', 'query', 'url', 'prompt', 'description', 'skill'):
            if o.get(k):
                return str(o[k])
        try:
            return json.dumps(o, ensure_ascii=False)
        except Exception:
            pass
    return str(inp or '')


def _res_text(b):
    out = b.get('result') or b.get('output') or b.get('errorText') or ''
    o = _pydict(out)
    if isinstance(o, dict):
        for k in ('output', 'text', 'error', 'content'):
            if o.get(k):
                v = o[k]
                if isinstance(v, str):
                    return v
                if isinstance(v, list):
                    return '\n'.join(x.get('text', '') for x in v if isinstance(x, dict))
                return json.dumps(v, ensure_ascii=False)
    return str(out)


def extract(cfg=None):
    p = (cfg or {}).get('path') or default_db()
    if not os.path.exists(p):
        return []
    c = sqlite3.connect('file:%s?mode=ro' % p.replace('\\', '/'), uri=True)
    c.row_factory = sqlite3.Row
    proj, cwd_of = {}, {}
    try:
        for r in c.execute('select id,name,path from projects'):
            proj[r['id']] = r['name'] or r['path']
    except Exception:
        pass
    try:
        for r in c.execute('select id, worktree_path from chats'):
            cwd_of[r['id']] = r['worktree_path'] or ''
    except Exception:
        pass

    sessions = []
    try:
        chat_rows = list(c.execute('select * from chats'))
    except Exception:
        chat_rows = []
    for ch in chat_rows:
        if ch['deleted_at'] if 'deleted_at' in ch.keys() else False:
            continue
        msgs = []
        rows = list(c.execute('select role,parts,created_at,sequence from messages where chat_id=? order by sequence', (ch['id'],)))
        for m in rows:
            ts = int(m['created_at'] or 0) * 1000
            try:
                parts = json.loads(m['parts'] or '[]')
            except Exception:
                parts = []
            if m['role'] == 'user':
                buf = []
                for b in parts:
                    if not isinstance(b, dict):
                        continue
                    bt = b.get('type', '')
                    if bt == 'text' and b.get('text'):
                        buf.append(b['text'])
                    elif bt == 'link' and (b.get('text') or b.get('href')):
                        buf.append(b.get('text') or b.get('href'))
                    elif bt == 'data-image':
                        buf.append('[图片]')
                body = clean('\n'.join(buf))
                if body:
                    msgs.append({'r': 'u', 'ts': ts, 'parts': [{'t': 'text', 'c': body[:4000]}]})
            else:
                aparts = []
                for b in parts:
                    if not isinstance(b, dict):
                        continue
                    bt = b.get('type', '')
                    if bt == 'text':
                        c0 = clean(b.get('text', ''))
                        if c0:
                            aparts.append({'t': 'text', 'c': c0})
                    elif bt == 'tool-Thinking':
                        o = _pydict(b.get('input'))
                        t0 = (o or {}).get('text') if isinstance(o, dict) else ''
                        if t0:
                            aparts.append({'t': 'think', 'c': trunc(t0, MAX_THINK)})
                    elif bt.startswith('tool-') and bt not in ('tool-Thinking', 'tool-AskUserQuestion'):
                        nm = b.get('toolName') or bt[5:]
                        if nm.startswith('mcp__qw-builtin__'):
                            nm = nm[len('mcp__qw-builtin__'):]
                        part = {'t': 'tool', 'n': nm,
                                'a': trunc(_arg_summary(b.get('input')), MAX_A),
                                'r': trunc(_res_text(b), MAX_R),
                                'st': 'err' if (b.get('state') == 'output-error' or b.get('errorText')) else 'ok'}
                        aparts.append(part)
                    elif bt == 'error':
                        c0 = (b.get('text') or '') + (' ' + str(b.get('errorCode')) if b.get('errorCode') else '')
                        aparts.append({'t': 'err', 'c': c0.strip()})
                if aparts:
                    msgs.append({'r': 'a', 'ts': ts, 'parts': aparts})
        if not any(m['r'] == 'u' for m in msgs):
            continue
        st = int(ch['created_at'] or 0) * 1000
        en = int(ch['updated_at'] or 0) * 1000
        # 修正首末时间到消息级
        valid_u = [m['ts'] for m in msgs if m['r'] == 'u' and m['ts']]
        if valid_u:
            st = min(valid_u)
        if en < st:
            en = st
        first_u = next((''.join(p.get('c', '') for p in m.get('parts', [])) for m in msgs if m['r'] == 'u'), '')
        title = ch['name'] or first_u[:30]
        group = proj.get(ch['project_id']) or '千问办公'
        cwd = cwd_of.get(ch['id']) or group
        sessions.append(make_session('qwen', ch['id'], title, group, cwd, msgs, st, en))
    c.close()
    return sessions
