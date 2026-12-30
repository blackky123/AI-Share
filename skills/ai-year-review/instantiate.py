#!/usr/bin/env python3
"""从「纸质年鉴」模板实例化一个年度 AI 使用盘点看板项目。

用法：
    python instantiate.py <目标目录> [--title ...] [--year 2026] [--edition Windows]
                          [--agent-nav 六端] [--platform-count-cn 六] [--span-days-cn 七十三]
                          [--data "已有项目/data"]
"""
import argparse, os, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "template")

DEFAULTS = {
    "{{TITLE}}": "2026 AI使用年度盘点（Windows）",
    "{{SUBTITLE}}": "纸质年鉴版 · 多 Agent 会话全景",
    "{{TITLE_EN}}": "ANNUAL AI USAGE REPORT",
    "{{YEAR}}": "2026",
    "{{EDITION}}": "Windows",
    "{{AGENT_NAV}}": "六端",
    "{{AGENT_KICKER}}": "SIX AGENTS",
    "{{PLATFORM_COUNT_CN}}": "六",
    "{{SPAN_DAYS_CN}}": "七十三",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="新项目输出目录（不能非空）")
    ap.add_argument("--title")
    ap.add_argument("--subtitle")
    ap.add_argument("--title-en")
    ap.add_argument("--year")
    ap.add_argument("--edition")
    ap.add_argument("--agent-nav", help="导航里的平台称谓，如 六端 / 四端 / 五平台")
    ap.add_argument("--agent-kicker", help="英文小标，如 SIX AGENTS / FOUR AGENTS")
    ap.add_argument("--platform-count-cn", help="中文平台数量，如 六 / 四 / 五")
    ap.add_argument("--span-days-cn", help="中文跨度天数，如 七十三 / 三十")
    ap.add_argument("--data", help="可选：复用已有项目的 data 目录直接预览")
    a = ap.parse_args()
    dst = os.path.abspath(a.target)
    if os.path.exists(dst) and os.listdir(dst):
        sys.exit(f"目标目录非空，已中止：{dst}")
    shutil.copytree(SRC, dst, dirs_exist_ok=True)

    vals = dict(DEFAULTS)
    mapping = {
        "{{TITLE}}": a.title, "{{SUBTITLE}}": a.subtitle, "{{TITLE_EN}}": a.title_en,
        "{{YEAR}}": a.year, "{{EDITION}}": a.edition, "{{AGENT_NAV}}": a.agent_nav,
        "{{AGENT_KICKER}}": a.agent_kicker, "{{PLATFORM_COUNT_CN}}": a.platform_count_cn,
        "{{SPAN_DAYS_CN}}": a.span_days_cn,
    }
    for k, v in mapping.items():
        if v:
            vals[k] = v

    p = os.path.join(dst, "index.html")
    s = open(p, encoding="utf-8").read()
    for k, v in vals.items():
        s = s.replace(k, v)
    open(p, "w", encoding="utf-8").write(s)

    if a.data:
        shutil.copytree(a.data, os.path.join(dst, "data"), dirs_exist_ok=True)
    agents = os.path.join(dst, "assets", "agents.js")
    if not os.path.exists(agents):
        shutil.copyfile(os.path.join(dst, "assets", "agents.example.js"), agents)

    print(f"已创建：{dst}")
    print("下一步：")
    print("  1) 修改 assets/agents.js 的 key/name/color/icon，并放入对应官方图标")
    print("  2) 修改 pipeline/agents.json 与 adapters/ 下的采集器（或复用 --data 预览）")
    print(f"  3) cd {os.path.join(dst, 'pipeline')} && python run_all.py")
    print("  4) 浏览器打开 index.html；需要单文件分发时运行 python embed.py <项目目录>")


if __name__ == "__main__":
    main()
