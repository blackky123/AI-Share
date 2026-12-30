# -*- coding: utf-8 -*-
"""导出纯 JSON / CSV 到 导出/，便于二次使用（不进网页）。"""
import os, json, csv

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')
EXP = os.path.join(ROOT, '导出')


def main():
    os.makedirs(EXP, exist_ok=True)
    with open(os.path.join(HERE, 'agents.json'), encoding='utf-8') as fh:
        keys = [a['key'] for a in json.load(fh)['agents'] if a.get('enabled', True)]
    rows = []
    for key in keys:
        s = open(os.path.join(DATA, key + '.js'), encoding='utf-8').read()
        arr = json.loads(s[s.index(']=[') + 2:].rstrip().rstrip(';'))
        with open(os.path.join(EXP, '会话_%s.json' % key), 'w', encoding='utf-8') as out:
            json.dump(arr, out, ensure_ascii=False)
        for sess in arr:
            for m in sess['msgs']:
                if m.get('r') == 'x':
                    rows.append({'agent': key, 'session_id': sess['id'], 'session_title': sess['title'],
                                 'time': sess['start'], 'role': 'x', 'text': m.get('t', '')})
                    continue
                for p in m.get('parts', []):
                    if p.get('t') == 'text':
                        rows.append({'agent': key, 'session_id': sess['id'], 'session_title': sess['title'],
                                     'time': sess['start'], 'role': m['r'], 'tool': '', 'text': p.get('c', '')})
                    elif p.get('t') == 'tool':
                        rows.append({'agent': key, 'session_id': sess['id'], 'session_title': sess['title'],
                                     'time': sess['start'], 'role': 'tool', 'tool': p.get('n', ''),
                                     'text': 'ARGS: ' + (p.get('a') or '') + '\nRESULT: ' + (p.get('r') or '')})
                    elif p.get('t') == 'think':
                        rows.append({'agent': key, 'session_id': sess['id'], 'session_title': sess['title'],
                                     'time': sess['start'], 'role': 'think', 'tool': '', 'text': p.get('c', '')})

    with open(os.path.join(EXP, '全量对话_明细.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['agent', 'session_id', 'session_title', 'time', 'role', 'tool', 'text'])
        w.writeheader()
        w.writerows(rows)

    p = open(os.path.join(DATA, 'prompts.js'), encoding='utf-8').read()
    prompts = json.loads(p[p.index('=[') + 1:].rstrip().rstrip(';'))
    with open(os.path.join(EXP, '我的提问清单.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['序号', 'agent', '会话标题', 'session_id', '字数', '提问内容'])
        for i, x in enumerate(prompts, 1):
            w.writerow([i, x['a'], x['st'], x['s'], x['n'], x['t']])
    print('rows', len(rows), 'prompts', len(prompts))


if __name__ == '__main__':
    main()