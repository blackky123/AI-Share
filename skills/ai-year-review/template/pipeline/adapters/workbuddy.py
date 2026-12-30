# -*- coding: utf-8 -*-
"""WorkBuddy 适配器：~/.workbuddy/projects/<项目>/<会话>.jsonl

事件流：message(user/assistant) / reasoning / function_call / function_call_result
        ai-title / custom-title / session-meta
"""
import os, json, glob
from core import (clean, strip_injected, classify_user, first_line_title, group_from_path,
                  make_session, trunc, MAX_A, MAX_R, MAX_THINK)


def default_base():
    return os.path.join(os.path.expanduser('~'), '.workbuddy', 'projects')


def extract(cfg=None):
    base = (cfg or {}).get('path') or default_base()
    if not os.path.isdir(base):
        return []
    out = []
    for proj in sorted(os.listdir(base)):
        pdir = os.path.join(base, proj)
        if not os.path.isdir(pdir):
            continue
        for f in sorted(glob.glob(os.path.join(pdir, '*.jsonl'))):
            s = _read_session(f, proj)
            if s:
                out.append(s)
    return out


def _text_of(blocks):
    if isinstance(blocks, str):
        return blocks
    if not isinstance(blocks, list):
        return ''
    buf = []
    for b in blocks:
        if isinstance(b, dict) and b.get('type') in ('input_text', 'output_text', 'text', 'reasoning_text'):
            buf.append(b.get('text', ''))
        elif isinstance(b, str):
            buf.append(b)
    return ''.join(buf)


def _read_session(path, fallback_group):
    sid = os.path.basename(path)[:-6]
    title, cwd, model = '', '', ''
    msgs = []
    tools_by_call = {}
    cur_a = None
    first_ts = last_ts = None
    ts_min = lambda a, b: a if b is None else (b if a is None else min(a, b))
    ts_max = lambda a, b: a if b is None else (b if a is None else max(a, b))
    try:
        with open(path, encoding='utf-8', errors='ignore') as fh:
            for line in fh:
                if not line.strip():
                    continue
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                t = d.get('type')
                ts = d.get('timestamp')
                ts = int(ts) if isinstance(ts, (int, float)) else 0
                if t == 'ai-title':
                    title = d.get('aiTitle') or title
                    cwd = d.get('cwd') or cwd
                elif t == 'custom-title':
                    title = d.get('customTitle') or title
                elif t == 'session-meta':
                    cwd = (d.get('meta') or {}).get('cwd') or cwd
                elif t == 'message':
                    role = d.get('role')
                    cwd = d.get('cwd') or cwd
                    blocks = d.get('content') or []
                    if role == 'user':
                        raw = _text_of(blocks)
                        q = strip_injected(raw)
                        if not q:
                            continue
                        kind, q = classify_user(q)
                        if kind == 'x':
                            msgs.append({'r': 'x', 't': q, 'ts': ts})
                            continue
                        msgs.append({'r': 'u', 'ts': ts, 'parts': [{'t': 'text', 'c': q}]})
                        cur_a = None
                    elif role == 'assistant':
                        txt = clean(_text_of(blocks))
                        if txt:
                            if cur_a is None:
                                cur_a = {'r': 'a', 'ts': ts, 'parts': []}
                                msgs.append(cur_a)
                            cur_a['parts'].append({'t': 'text', 'c': txt})
                    if ts:
                        first_ts = ts_min(first_ts, ts)
                        last_ts = ts_max(last_ts, ts)
                elif t == 'reasoning':
                    txt = clean(_text_of(d.get('content')) or _text_of(d.get('rawContent')))
                    md = (d.get('providerData') or {}).get('model')
                    model = model or md or ''
                    if txt:
                        if cur_a is None:
                            cur_a = {'r': 'a', 'ts': ts, 'parts': []}
                            msgs.append(cur_a)
                        cur_a['parts'].append({'t': 'think', 'c': trunc(txt, MAX_THINK)})
                    if ts:
                        first_ts = ts_min(first_ts, ts)
                        last_ts = ts_max(last_ts, ts)
                elif t == 'function_call':
                    args = d.get('arguments')
                    if isinstance(args, (dict, list)):
                        args = json.dumps(args, ensure_ascii=False)
                    part = {'t': 'tool', 'n': d.get('name') or 'tool',
                            'a': trunc(str(args or ''), MAX_A), 'r': '', 'st': 'ok'}
                    if d.get('callId'):
                        tools_by_call[d['callId']] = part
                    if cur_a is None:
                        cur_a = {'r': 'a', 'ts': ts, 'parts': []}
                        msgs.append(cur_a)
                    cur_a['parts'].append(part)
                    if ts:
                        first_ts = ts_min(first_ts, ts)
                        last_ts = ts_max(last_ts, ts)
                elif t == 'function_call_result':
                    out = d.get('output')
                    if isinstance(out, dict):
                        res = out.get('text') or json.dumps(out, ensure_ascii=False)
                    else:
                        res = str(out or '')
                    st = 'ok'
                    if str(d.get('status') or '').lower() not in ('', 'completed', 'success'):
                        st = 'err'
                    part = tools_by_call.get(d.get('callId'))
                    if part is not None:
                        part['r'] = trunc(res, MAX_R)
                        part['st'] = st
                    if ts:
                        first_ts = ts_min(first_ts, ts)
                        last_ts = ts_max(last_ts, ts)
    except Exception:
        return None
    if not any(m['r'] == 'u' for m in msgs):
        return None
    if not title:
        title = first_line_title(next((''.join(p.get('c', '') for p in m.get('parts', []))
                                        for m in msgs if m['r'] == 'u'), ''))
    group = group_from_path(cwd) if cwd else fallback_group
    return make_session('workbuddy', sid, title, group, cwd, msgs, first_ts, last_ts, model)
