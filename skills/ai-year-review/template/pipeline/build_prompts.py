# -*- coding: utf-8 -*-
"""提取所有用户提问 -> data/prompts.js（检索页用）。"""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')


def main():
    with open(os.path.join(HERE, 'agents.json'), encoding='utf-8') as fh:
        keys = [a['key'] for a in json.load(fh)['agents'] if a.get('enabled', True)]
    out = []
    for key in keys:
        s = open(os.path.join(DATA, key + '.js'), encoding='utf-8').read()
        for sess in json.loads(s[s.index(']=[') + 2:].rstrip().rstrip(';')):
            for m in sess['msgs']:
                if m['r'] == 'u':
                    t = ''.join(p.get('c', '') for p in m.get('parts', []) if p.get('t') == 'text')
                    out.append({'a': key, 's': sess['id'], 'st': sess['title'], 't': t[:4000], 'n': len(t), 'ts': m.get('ts', 0)})
    with open(os.path.join(DATA, 'prompts.js'), 'w', encoding='utf-8') as fh:
        fh.write('window.PROMPTS=')
        json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))
        fh.write(';\n')
    print('prompts', len(out))


if __name__ == '__main__':
    main()