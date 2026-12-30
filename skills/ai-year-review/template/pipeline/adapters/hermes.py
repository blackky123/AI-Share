# -*- coding: utf-8 -*-
"""Hermes 适配器：%LOCALAPPDATA%/hermes/state.db（sessions + messages）

messages: role=user/assistant/tool；assistant 带 content、reasoning（思考）、tool_calls(JSON)；
          tool 消息带 tool_call_id 与 content（工具结果）。
"""
import os, json, sqlite3
from core import clean, make_session, trunc, MAX_A, MAX_R, MAX_THINK


def default_db():
    return os.path.join(os.environ.get('LOCALAPPDATA', ''), 'hermes', 'state.db')


def _args_summary(args):
    if isinstance(args, (dict, list)):
        try:
            return json.dumps(args, ensure_ascii=False)
        except Exception:
            return str(args)
    return str(args or '')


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
        cur_a = None
        tools_by_id = {}
        rows = list(c.execute(
            'select role,content,tool_call_id,tool_calls,tool_name,timestamp,reasoning from messages where session_id=? order by timestamp, id', (sid,)))
        for r in rows:
            try:
                ts = int(float(r['timestamp'] or 0) * 1000)
            except Exception:
                ts = 0
            role = r['role']
            content = clean(str(r['content'] or ''))
            if role == 'user':
                if content:
                    msgs.append({'r': 'u', 'ts': ts, 'parts': [{'t': 'text', 'c': content[:4000]}]})
                    cur_a = None
            elif role == 'assistant':
                if cur_a is None:
                    cur_a = {'r': 'a', 'ts': ts, 'parts': []}
                    msgs.append(cur_a)
                rc = clean(str(r['reasoning'] or ''))
                if rc:
                    cur_a['parts'].append({'t': 'think', 'c': trunc(rc, MAX_THINK)})
                if content:
                    cur_a['parts'].append({'t': 'text', 'c': content})
                tcs = r['tool_calls']
                if tcs:
                    try:
                        arr = json.loads(tcs) if isinstance(tcs, str) else tcs
                    except Exception:
                        arr = []
                    if isinstance(arr, dict):
                        arr = [arr]
                    for tc in arr or []:
                        fn = (tc or {}).get('function') or tc or {}
                        part = {'t': 'tool', 'n': fn.get('name') or (tc or {}).get('name') or 'tool',
                                'a': trunc(_args_summary(fn.get('arguments') or fn.get('input')), MAX_A),
                                'r': '', 'st': 'ok'}
                        cid = (tc or {}).get('id')
                        if cid:
                            tools_by_id[cid] = part
                        cur_a['parts'].append(part)
            elif role == 'tool':
                part = tools_by_id.get(r['tool_call_id'])
                if part is None:
                    part = {'t': 'tool', 'n': r['tool_name'] or 'tool', 'a': '', 'r': '', 'st': 'ok'}
                    if cur_a is None:
                        cur_a = {'r': 'a', 'ts': ts, 'parts': []}
                        msgs.append(cur_a)
                    cur_a['parts'].append(part)
                part['r'] = trunc(content, MAX_R)
                if content.lower().startswith(('error', 'traceback')) or 'failed' in content[:80].lower():
                    part['st'] = 'err'
        if not any(m['r'] == 'u' for m in msgs):
            continue
        try:
            st = int(float(s['started_at'] or 0) * 1000)
        except Exception:
            st = 0
        try:
            en = int(float(s['last_activity_at'] or s['ended_at'] or 0) * 1000) or st
        except Exception:
            en = st
        if not st:
            ts_all = [m['ts'] for m in msgs if m.get('ts')]
            st = min(ts_all) if ts_all else 0
            en = max(ts_all) if ts_all else st
        title = s['title'] or s['display_name'] or ''
        if not title:
            title = next((''.join(p.get('c', '') for p in m.get('parts', [])) for m in msgs if m['r'] == 'u'), '')[:30]
        cwd = s['cwd'] or ''
        group = cwd.replace('/', '\\').rstrip('\\').split('\\')[-1] if cwd else (s['source'] or 'Hermes')
        sessions.append(make_session('hermes', sid, title, group, cwd, msgs, st, en, s['model'] or ''))
    c.close()
    return sessions
