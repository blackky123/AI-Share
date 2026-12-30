# -*- coding: utf-8 -*-
"""豆包（Agent 模式）适配器：
   %LOCALAPPDATA%/Doubao/User Data/Default/.doubao/agent_mode/workspace/.sessions/<会话>/
       agents/<agent>/system/assignment.md   —— 每轮需求 + 时间戳（权威）
       agents/<agent>/system/trajectory.jsonl —— 助手输出、工具调用与结果（无时间戳，按顺序挂到轮次）
   普通聊天存在字节服务端，本地 messages.db / im.db 为加密库，无法提取。
"""
import os, re, json, glob, datetime
from core import (clean, classify_user, first_line_title, make_session,
                  trunc, MAX_A, MAX_R, MAX_THINK)


def default_base():
    return os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Doubao', 'User Data',
                        'Default', '.doubao', 'agent_mode', 'workspace', '.sessions')


def extract(cfg=None):
    base = (cfg or {}).get('path') or default_base()
    if not os.path.isdir(base):
        return []
    out = []
    for sdir in sorted(glob.glob(os.path.join(base, '*'))):
        if os.path.isdir(sdir):
            s = _read_session(sdir)
            if s:
                out.append(s)
    return out


def _turns(sdir):
    turns = []
    for asg in sorted(glob.glob(os.path.join(sdir, 'agents', '*', 'system', 'assignment.md'))):
        try:
            txt = open(asg, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        for m in re.finditer(r'## \[([0-9T:\-\.]+Z?)\]\s*(?:需求|Requirement)\s*\n(.*?)(?=\n## \[|\Z)', txt, re.S):
            body = clean(m.group(2))
            if body:
                turns.append((m.group(1), body))
    return turns


def _content_text(content):
    if isinstance(content, list):
        return '\n'.join(b.get('text', '') for b in content if isinstance(b, dict) and b.get('type') == 'text')
    return str(content or '')


def _read_session(sdir):
    sid = os.path.basename(sdir)
    turns = _turns(sdir)
    if not turns:
        return None
    tss = []
    for t in turns:
        try:
            tss.append(int(datetime.datetime.fromisoformat(t[0].replace('Z', '+00:00')).timestamp() * 1000))
        except Exception:
            tss.append(0)
    segs = [[] for _ in turns]
    cur = 0
    norm = lambda s: re.sub(r'\s+', '', s)[:60]
    for f in sorted(glob.glob(os.path.join(sdir, 'agents', '*', 'system', 'trajectory.jsonl'))):
        try:
            fh = open(f, encoding='utf-8', errors='ignore')
        except Exception:
            continue
        try:
            for line in fh:
                if not line.strip():
                    continue
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                role = d.get('role')
                text = clean(_content_text(d.get('content')))
                if role == 'user':
                    n = norm(text)
                    for i, t in enumerate(turns):
                        if i >= cur and (norm(t[1]) in n or n in norm(t[1])):
                            cur = i
                            break
                    continue
                if cur >= len(segs):
                    continue
                if role == 'assistant':
                    if text:
                        segs[cur].append({'t': 'text', 'c': text})
                    for tc in (d.get('tool_calls') or []):
                        fn = (tc or {}).get('function') or {}
                        args = fn.get('arguments')
                        if isinstance(args, (dict, list)):
                            args = json.dumps(args, ensure_ascii=False)
                        part = {'t': 'tool', 'n': fn.get('name') or 'tool',
                                'a': trunc(str(args or ''), MAX_A), 'r': '', 'st': 'ok'}
                        segs[cur].append(part)
                elif role == 'tool':
                    # 结果挂到最近一个同 call_id 的工具（无 id 则最近一个未填充的工具）
                    for p in reversed(segs[cur]):
                        if p.get('t') == 'tool' and not p.get('r'):
                            p['r'] = trunc(text, MAX_R)
                            break
        finally:
            fh.close()

    msgs = []
    for i, t in enumerate(turns):
        kind, body = classify_user(t[1])
        if kind == 'x':
            msgs.append({'r': 'x', 't': trunc(body, 800), 'ts': tss[i]})
            continue
        msgs.append({'r': 'u', 'ts': tss[i], 'parts': [{'t': 'text', 'c': body[:4000]}]})
        if segs[i]:
            msgs.append({'r': 'a', 'ts': tss[i], 'parts': segs[i]})
    valid = [x for x in tss if x]
    first_ts = min(valid) if valid else 0
    last_ts = max(valid) if valid else 0
    month = datetime.datetime.fromtimestamp(first_ts / 1000).strftime('%Y-%m') if first_ts else '未知'
    return make_session('doubao', sid, first_line_title(turns[0][1]),
                        '豆包 Agent · ' + month, sdir, msgs, first_ts, last_ts)
