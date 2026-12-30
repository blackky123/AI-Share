# -*- coding: utf-8 -*-
"""采集入口：按 registry 逐个跑适配器，产出 data/<agent>.js + assets/agents.js + data/summary.json。"""
import os, sys, json, time, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'adapters'))

from core import write_agent_js


def load_registry():
    with open(os.path.join(HERE, 'agents.json'), encoding='utf-8') as fh:
        cfg = json.load(fh)
    return cfg, [a for a in cfg['agents'] if a.get('enabled', True)]


def write_site_config(agents):
    fields = ('key', 'name', 'short', 'desc', 'color', 'icon')
    payload = [{k: a.get(k, '') for k in fields} for a in agents]
    with open(os.path.join(ROOT, 'assets', 'agents.js'), 'w', encoding='utf-8') as fh:
        fh.write('window.AGENTS=')
        json.dump(payload, fh, ensure_ascii=False, indent=1)
        fh.write(';\n')


def summarize(sessions):
    return {
        'sessions': len(sessions),
        'turns': sum(s['turns'] for s in sessions),
        'userChars': sum(s['userChars'] for s in sessions),
        'aiChars': sum(s['aiChars'] for s in sessions),
        'tools': sum(s['tools'] for s in sessions),
        'thinks': sum(s['thinks'] for s in sessions),
        'first': min([s['start'] for s in sessions if s['start']], default=''),
        'last': max([s['end'] for s in sessions if s['end']], default=''),
    }


def main(only=None):
    os.makedirs(DATA, exist_ok=True)
    full_cfg, agents = load_registry()
    if only:
        agents = [a for a in agents if a['key'] in only]
    write_site_config([a for a in full_cfg['agents'] if a.get('enabled', True)])
    summary = {}
    if only and os.path.exists(os.path.join(DATA, 'summary.json')):
        with open(os.path.join(DATA, 'summary.json'), encoding='utf-8') as fh:
            summary = json.load(fh)
    for a in agents:
        key, mod = a['key'], a['adapter']
        t0 = time.time()
        try:
            adapter = importlib.import_module(mod)
            ss = adapter.extract(a)
        except Exception as e:
            import traceback
            traceback.print_exc()
            print('[ERR] %-10s %s: %s' % (key, mod, e))
            ss = []
        ss.sort(key=lambda s: s['startTs'])
        write_agent_js(DATA, key, ss)
        summary[key] = summarize(ss)
        sz = os.path.getsize(os.path.join(DATA, key + '.js')) / 1048576
        print('%-10s sessions=%-4d turns=%-5d tools=%-6d thinks=%-5d %5.1fMB %.1fs' % (
            key, len(ss), summary[key]['turns'], summary[key]['tools'], summary[key]['thinks'], sz, time.time() - t0))
    with open(os.path.join(DATA, 'summary.json'), 'w', encoding='utf-8') as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)
    return summary


if __name__ == '__main__':
    main(sys.argv[1:] or None)