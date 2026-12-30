# -*- coding: utf-8 -*-
"""一条命令跑完：采集 -> 统计 -> 提问清单 -> 导出。"""
import os, sys, runpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def step(module):
    print('\n=== %s ===' % module)
    runpy.run_module(module, run_name='__main__')


if __name__ == '__main__':
    step('extract')
    step('build_stats')
    step('build_prompts')
    step('export')
    print('\n完成。打开 index.html 查看。')