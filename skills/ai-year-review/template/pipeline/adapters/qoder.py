# -*- coding: utf-8 -*-
"""Qoder CN 适配器：~/.qoder-cn/projects/<项目>/<会话>.jsonl（Claude Code 同构格式）

按 active-leaf → parentUuid 链重建当前分支；thinking / text / tool_use / tool_result 归为一轮。
"""
import os, re, json, glob, datetime
from core import (clean, classify_user, first_line_title, group_from_path,
                  make_session, trunc, MAX_A, MAX_R, MAX_THINK)


def default_roots():
    home = os.path.expanduser('~')
    return [os.path.join(home, '.qoder-cn', 'projects'), os.path.join(home, '.qoder', 'projects')]


def extract(cfg=None):
    roots = (cfg or {}).get('paths') or default_roots()
    out = []
    for base in roots:
        if not os.path.isdir(base):
            continue
        for pdir in sorted(glob.glob(os.path.join(base, '*'))):
            if not os.path.isdir(pdir):
                continue
            for f in sorted(glob.glob(os.path.join(pdir, '*.jsonl'))):
                s = _read_session(f, os.path.basename(pdir))
                if s:
                    out.append(s)
    return out


def _ts(raw):
    if isinstance(raw, str):
        try:
            return int(datetime.datetime.fromisoformat(raw.replace('Z', '+00:00')).timestamp() * 1000)
        except Exception:
            return 0
    if isinstance(raw, (int, float)):
        return int(raw)
    return 0


def _result_text(b):
    c = b.get('content')
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        buf = []
        for x in c:
            if isinstance(x, dict) and x.get('type') == 'text':
                buf.append(x.get('text', ''))
            elif isinstance(x, str):
                buf.append(x)
        return '\n'.join(buf)
    return str(c or '')


def _arg_summary(inp):
    if isinstance(inp, dict):
        for k in ('command', 'file_path', 'filepath', 'path', 'pattern', 'query', 'url', 'description', 'prompt'):
            if inp.get(k):
                v = inp[k]
                return str(v)
    try:
        return json.dumps(inp, ensure_ascii=False)
    except Exception:
        return str(inp)


def _read_session(path, fallback_group):
    sid = os.path.basename(path)[:-6]
    entries = []
    leaf = None
    title, cwd = '', ''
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
                if t == 'workspace-directories' and d.get('directories'):
                    cwd = cwd or d['directories'][0]
                elif t == 'summary' and d.get('summary'):
                    title = d['summary']
                elif t == 'active-leaf' and d.get('leafUuid'):
                    leaf = d['leafUuid']
                elif t in ('user', 'assistant'):
                    entries.append(d)
    except Exception:
        return None
    if not entries:
        return None

    # 重建当前分支
    by_uuid = {e.get('uuid'): e for e in entries if e.get('uuid')}
    chain = []
    cur = leaf
    guard = 0
    while cur and guard < 100000:
        guard += 1
        e = by_uuid.get(cur)
        if e is None:
            break
        chain.append(e)
        cur = e.get('parentUuid')
    chain.reverse()
    # 部分会话记录有压缩/断链，链上用户提问数明显少于文件内全部时，按文件顺序全量重建
    def _has_user(e):
        if e.get('type') != 'user':
            return False
        c = (e.get('message') or {}).get('content')
        if isinstance(c, str):
            return bool(c.strip())
        if isinstance(c, list):
            return any(isinstance(b, dict) and b.get('type') == 'text' and (b.get('text') or '').strip() for b in c)
        return False

    all_entries = [e for e in entries if not e.get('isSidechain')]
    if sum(1 for e in chain if _has_user(e)) < sum(1 for e in all_entries if _has_user(e)):
        chain = all_entries

    msgs = []
    tools_by_id = {}
    cur_a = None
    first_ts = last_ts = None
    ts_min = lambda a, b: a if b is None else (b if a is None else min(a, b))
    ts_max = lambda a, b: a if b is None else (b if a is None else max(a, b))
    for d in chain:
        t = d.get('type')
        ts = _ts(d.get('timestamp'))
        cwd = d.get('cwd') or cwd
        blocks = (d.get('message') or {}).get('content')
        if isinstance(blocks, str):
            blocks = [{'type': 'text', 'text': blocks}]
        if not isinstance(blocks, list):
            continue
        if t == 'user':
            texts, has_tool_res = [], False
            for b in blocks:
                if not isinstance(b, dict):
                    continue
                if b.get('type') == 'tool_result':
                    has_tool_res = True
                    part = tools_by_id.get(b.get('tool_use_id'))
                    if part is not None:
                        part['r'] = trunc(_result_text(b), MAX_R)
                        part['st'] = 'err' if b.get('is_error') else 'ok'
                elif b.get('type') == 'text':
                    texts.append(b.get('text', ''))
            body = clean('\n'.join(x for x in texts if x))
            # 子会话委派消息：<qoder_delegated_input_sources>…</qoder_delegated_input_sources> 属于平台注入
            m = re.search(r'<qoder_delegated_input_sources>[\s\S]*?</qoder_delegated_input_sources>', body)
            if m:
                msgs.append({'r': 'x', 't': trunc(m.group(0), 1200), 'ts': ts})
                body = clean(body.replace(m.group(0), ''))
            if body.startswith('Base directory for this skill'):
                msgs.append({'r': 'x', 't': trunc(body, 800), 'ts': ts})
                cur_a = None
            elif body:
                kind, body = classify_user(body)
                if kind == 'u':
                    msgs.append({'r': 'u', 'ts': ts, 'parts': [{'t': 'text', 'c': body}]})
                    cur_a = None
                else:
                    msgs.append({'r': 'x', 't': trunc(body, 800), 'ts': ts})
                    cur_a = None
            elif has_tool_res:
                pass
            else:
                continue
            if ts:
                first_ts = ts_min(first_ts, ts)
                last_ts = ts_max(last_ts, ts)
        else:  # assistant
            if cur_a is None:
                cur_a = {'r': 'a', 'ts': ts, 'parts': []}
                msgs.append(cur_a)
            for b in blocks:
                if not isinstance(b, dict):
                    continue
                bt = b.get('type')
                if bt == 'thinking':
                    c = clean(b.get('thinking') or b.get('text') or '')
                    if c:
                        cur_a['parts'].append({'t': 'think', 'c': trunc(c, MAX_THINK)})
                elif bt == 'text':
                    c = clean(b.get('text') or '')
                    if c:
                        cur_a['parts'].append({'t': 'text', 'c': c})
                elif bt == 'tool_use':
                    part = {'t': 'tool', 'n': b.get('name') or 'tool',
                            'a': trunc(_arg_summary(b.get('input')), MAX_A), 'r': '', 'st': 'ok'}
                    if b.get('id'):
                        tools_by_id[b['id']] = part
                    cur_a['parts'].append(part)
            if ts:
                first_ts = ts_min(first_ts, ts)
                last_ts = ts_max(last_ts, ts)

    if not any(m['r'] == 'u' for m in msgs):
        return None
    if not title or title.strip().startswith('<'):
        cand = ''
        for m in msgs:
            if m['r'] != 'u':
                continue
            t0 = ''.join(p.get('c', '') for p in m.get('parts', []))
            if t0.startswith('调用技能') or t0.strip().startswith('<'):
                continue
            cand = t0
            break
        title = first_line_title(cand)
    group = group_from_path(cwd) if cwd else fallback_group
    return make_session('qoder', sid, title, group, cwd, msgs, first_ts, last_ts)