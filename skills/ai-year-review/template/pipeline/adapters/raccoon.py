# -*- coding: utf-8 -*-
"""商汤小浣熊适配器：%APPDATA%/office-raccoon/local-chat.sqlite3（sessions + messages）

messages.payload_json 里存 role / type / content；type:
  text（用户或助手正文）/ generate（助手生成正文）/ change_set（变更集）
"""
import os, ast, json, sqlite3
from core import clean, make_session, trunc


def default_db():
    return os.path.join(os.environ.get('APPDATA', ''), 'office-raccoon', 'local-chat.sqlite3')


def _pydict(s):
    if isinstance(s, dict):
        return s
    if not isinstance(s, str):
        return None
    try:
        return ast.literal_eval(s)
    except Exception:
        try:
            return json.loads(s)
        except Exception:
            return None


def extract(cfg=None):
    p = (cfg or {}).get('path') or default_db()
    if not os.path.exists(p):
        return []
    c = sqlite3.connect('file:%s?mode=ro' % p.replace('\\', '/'), uri=True)
    c.row_factory = sqlite3.Row
    sessions = []
    for s in list(c.execute('select * from sessions')):
        sid = s['id']
        msgs = []
        rows = list(c.execute(
            'select role,type,payload_json,created_at_ms from messages where session_id=? order by seq', (sid,)))
        for r in rows:
            try:
                o = json.loads(r['payload_json'] or '{}')
            except Exception:
                continue
            ts = int(o.get('created_at') or r['created_at_ms'] or s['created_at_ms'] or 0)
            typ = r['type'] or o.get('type') or 'text'
            content = o.get('content')
            if isinstance(content, dict):
                content = json.dumps(content, ensure_ascii=False)
            content = str(content or '')
            if r['role'] == 'user':
                att = o.get('attachments') or []
                if att:
                    content = content + '\n[附件 ' + str(len(att)) + ' 个]'
                body = clean(content)
                if body:
                    msgs.append({'r': 'u', 'ts': ts, 'parts': [{'t': 'text', 'c': body[:4000]}]})
            else:
                if typ == 'change_set':
                    oo = _pydict(content) or {}
                    sm = (oo.get('summary') or {}) if isinstance(oo, dict) else {}
                    desc = '变更集：新增 %s / 修改 %s / 删除 %s' % (sm.get('added', 0), sm.get('modified', 0), sm.get('deleted', 0))
                    msgs.append({'r': 'a', 'ts': ts, 'parts': [{'t': 'tool', 'n': 'change_set', 'a': desc, 'r': '', 'st': 'ok'}]})
                else:
                    body = clean(content)
                    if body:
                        msgs.append({'r': 'a', 'ts': ts, 'parts': [{'t': 'text', 'c': trunc(body, 8000)}]})
        if not any(m['r'] == 'u' for m in msgs):
            continue
        st = int(s['created_at_ms'] or 0)
        en = int(s['updated_at_ms'] or s['last_chatted_at_ms'] or 0)
        if en < st:
            en = st
        title = s['title'] or ''
        if not title:
            title = next((''.join(p.get('c', '') for p in m.get('parts', [])) for m in msgs if m['r'] == 'u'), '')[:30]
        wd = (s['workspace_dir'] or '').rstrip('\\/')
        group = wd.replace('/', '\\').split('\\')[-1] if wd else (s['chat_type'] or '小浣熊')
        sessions.append(make_session('raccoon', sid, title, group, s['workspace_dir'] or '', msgs, st, en))
    c.close()
    return sessions
