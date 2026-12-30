# -*- coding: utf-8 -*-
"""聚合 data/<agent>.js -> data/stats.js（看板直接用）。"""
import os, json, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')

PROMPT_BINS = [('≤10 字', 10), ('11–50 字', 50), ('51–200 字', 200), ('201–500 字', 500), ('>500 字', 10 ** 9)]
TURN_BINS = [('1 次', 1, 1), ('2–5 次', 2, 5), ('6–15 次', 6, 15), ('16–30 次', 16, 30), ('31–60 次', 31, 60), ('60 次以上', 61, 10 ** 9)]


def load_registry():
    with open(os.path.join(HERE, 'agents.json'), encoding='utf-8') as fh:
        return [a for a in json.load(fh)['agents'] if a.get('enabled', True)]


def load(key):
    p = os.path.join(DATA, key + '.js')
    if not os.path.exists(p):
        print('[WARN] 缺少 %s，按 0 场处理' % p)
        return []
    s = open(p, encoding='utf-8').read()
    return json.loads(s[s.index(']=[') + 2:].rstrip().rstrip(';'))


def eff_duration(msgs, cap=15 * 60 * 1000):
    ts = sorted(m['ts'] for m in msgs if m.get('ts'))
    return sum(b - a for a, b in zip(ts, ts[1:]) if 0 < b - a <= cap)


def pbin(n):
    for i, (_, hi) in enumerate(PROMPT_BINS):
        if n <= hi:
            return i
    return len(PROMPT_BINS) - 1


def tbin(n):
    for i, (_, lo, hi) in enumerate(TURN_BINS):
        if lo <= n <= hi:
            return i
    return len(TURN_BINS) - 1


def main():
    agents, daily = {}, {}
    total = {'sessions': 0, 'turns': 0, 'userChars': 0, 'aiChars': 0,
             'durationMs': 0, 'effMs': 0, 'tools': 0, 'thinks': 0, 'messages': 0}
    first_all = last_all = None
    ex = {
        'hourWd': [[0] * 24 for _ in range(7)], 'hourly': [0] * 24, 'weekday': [0] * 7,
        'promptLen': [0] * len(PROMPT_BINS), 'turnDist': [0] * len(TURN_BINS),
        'tools': {}, 'groups': {}, 'clock': {},
    }
    candidates = []
    for a in load_registry():
        key = a['key']
        ss = load(key)
        dur = sum(max(0, s['endTs'] - s['startTs']) for s in ss)
        eff, days = 0, set()
        for s in ss:
            eff += eff_duration(s['msgs'])
            if s['startTs']:
                d = datetime.datetime.fromtimestamp(s['startTs'] / 1000).strftime('%Y-%m-%d')
                days.add(d)
                daily.setdefault(d, {})[key] = daily.setdefault(d, {}).get(key, 0) + s['turns']
            if s['endTs']:
                days.add(datetime.datetime.fromtimestamp(s['endTs'] / 1000).strftime('%Y-%m-%d'))
            # ---- 额外洞察：分组、会话榜单、分布 ----
            ex['turnDist'][tbin(s['turns'])] += 1
            gk = key + '\x00' + (s.get('group') or '未分组')
            g = ex['groups'].setdefault(gk, {'agent': key, 'group': s.get('group') or '未分组',
                                              'sessions': 0, 'turns': 0, 'userChars': 0})
            g['sessions'] += 1
            g['turns'] += s['turns']
            g['userChars'] += s['userChars']
            candidates.append({'agent': key, 'id': s['id'], 'title': s['title'], 'group': s.get('group') or '',
                               'turns': s['turns'], 'userChars': s['userChars'], 'aiChars': s['aiChars'],
                               'tools': s['tools'], 'thinks': s['thinks'], 'start': s['start'],
                               'minutes': round(max(0, s['endTs'] - s['startTs']) / 60000)})
            for m in s['msgs']:
                r = m.get('r')
                ts = m.get('ts') or 0
                if r == 'u':
                    if ts:
                        dt = datetime.datetime.fromtimestamp(ts / 1000)
                        ex['hourWd'][dt.weekday()][dt.hour] += 1
                        ex['hourly'][dt.hour] += 1
                        ex['weekday'][dt.weekday()] += 1
                        mins = dt.hour * 60 + dt.minute
                        c = ex['clock']
                        if 'latest' not in c or mins > c['latest']['mins']:
                            c['latest'] = {'mins': mins, 'hm': dt.strftime('%H:%M'), 'date': dt.strftime('%Y-%m-%d')}
                        if 'earliest' not in c or mins < c['earliest']['mins']:
                            c['earliest'] = {'mins': mins, 'hm': dt.strftime('%H:%M'), 'date': dt.strftime('%Y-%m-%d')}
                    txt = ''.join(p.get('c', '') for p in m.get('parts', []) if p.get('t') == 'text')
                    ex['promptLen'][pbin(len(txt))] += 1
                elif r == 'a':
                    for p in m.get('parts', []):
                        if p.get('t') == 'tool':
                            nm = (p.get('n') or 'tool').strip() or 'tool'
                            d = ex['tools'].setdefault(nm, {'total': 0, 'by': {}})
                            d['total'] += 1
                            d['by'][key] = d['by'].get(key, 0) + 1
        turns = sum(s['turns'] for s in ss)
        uc = sum(s['userChars'] for s in ss)
        longest = max(ss, key=lambda s: s['turns']) if ss else None
        agents[key] = {
            'sessions': len(ss), 'turns': turns, 'userChars': uc,
            'aiChars': sum(s['aiChars'] for s in ss),
            'tools': sum(s['tools'] for s in ss),
            'thinks': sum(s['thinks'] for s in ss),
            'durationMs': dur, 'effMs': eff,
            'activeDays': len(days),
            'first': min([s['start'] for s in ss if s['start']], default=''),
            'last': max([s['end'] for s in ss if s['end']], default=''),
            'avgCharsPerTurn': round(uc / turns) if turns else 0,
            'avgTurns': round(turns / len(ss), 1) if ss else 0,
            'longest': {'title': longest['title'], 'turns': longest['turns'], 'chars': longest['userChars']} if longest else None,
            'groups': len({s['group'] for s in ss}),
        }
        for k in ('sessions', 'turns', 'userChars', 'aiChars', 'tools', 'thinks'):
            total[k] += agents[key][k]
        total['durationMs'] += dur
        total['effMs'] += eff
        total['messages'] += sum(len(s['msgs']) for s in ss)
        f, l = agents[key]['first'], agents[key]['last']
        if f and (first_all is None or f < first_all):
            first_all = f
        if l and (last_all is None or l > last_all):
            last_all = l

    total['first'], total['last'] = first_all, last_all
    if first_all and last_all:
        d1 = datetime.datetime.strptime(first_all[:16], '%Y-%m-%d %H:%M')
        d2 = datetime.datetime.strptime(last_all[:16], '%Y-%m-%d %H:%M')
        total['spanDays'] = (d2.date() - d1.date()).days + 1
    else:
        total['spanDays'] = 0
    total['activeDays'] = len(daily)

    # 额外洞察：整理输出
    extra = {
        'hourWd': ex['hourWd'], 'hourly': ex['hourly'], 'weekday': ex['weekday'],
        'promptLen': {'labels': [b[0] for b in PROMPT_BINS], 'counts': ex['promptLen']},
        'turnDist': {'labels': [b[0] for b in TURN_BINS], 'counts': ex['turnDist']},
        'toolsTop': sorted(({'name': k, 'total': v['total'], 'by': v['by']} for k, v in ex['tools'].items()),
                           key=lambda x: -x['total'])[:12],
        'toolNames': len(ex['tools']),
        'groupsTop': sorted(ex['groups'].values(), key=lambda x: -x['turns'])[:12],
        'groupCount': len(ex['groups']),
        'topSessions': sorted(candidates, key=lambda x: (-x['turns'], -x['userChars']))[:10],
        'clock': {k: {'hm': v['hm'], 'date': v['date']} for k, v in ex['clock'].items()},
    }
    with open(os.path.join(DATA, 'stats.js'), 'w', encoding='utf-8') as fh:
        fh.write('window.STATS=')
        json.dump({'agents': agents, 'total': total, 'daily': daily, 'extra': extra}, fh, ensure_ascii=False, separators=(',', ':'))
        fh.write(';\n')
    print(json.dumps(total, ensure_ascii=False))
    print('hourly covered user msgs=%d / turns=%d; tools=%d kinds; groups=%d' % (
        sum(ex['hourly']), total['turns'], len(ex['tools']), len(ex['groups'])))
    print('top tools:', [(t['name'], t['total']) for t in extra['toolsTop'][:6]])
    print('top groups:', [(g['agent'], g['group'], g['turns']) for g in extra['groupsTop'][:6]])
    print('clock:', extra['clock'])


if __name__ == '__main__':
    main()