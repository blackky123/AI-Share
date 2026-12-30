#!/usr/bin/env python3
"""把纸质年鉴首页打包成单文件「全嵌版」HTML（CSS / JS / 图标全部内联）。

用法：
    python embed.py <项目目录> [--input index.html] [--output 全嵌版.html]

说明：
- 内联 assets/home.css、assets/home-light.css、assets/agents.js、data/stats.js、assets/home.js
- 把 agents.js 中 "assets/<key>.png" 转为 data:image/png;base64,...
- 生成的单文件首页可独立打开；若要点击进入会话详情/提问检索，仍需与 detail.html、
  prompts.html、data/ 同目录（或直接分发整个项目目录）。
"""
import argparse, base64, os, re


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project", help="看板项目目录")
    ap.add_argument("--input", default="index.html")
    ap.add_argument("--output", default="全嵌版.html")
    a = ap.parse_args()
    base = os.path.abspath(a.project)
    html = open(os.path.join(base, a.input), encoding="utf-8").read()

    def read(rel):
        return open(os.path.join(base, rel), encoding="utf-8").read()

    css_links = re.findall(r'<link rel="stylesheet" href="([^"]+)">', html)
    for rel in css_links:
        css = read(rel)
        html = html.replace(f'<link rel="stylesheet" href="{rel}">', "<style>\n" + css + "\n</style>")

    js_srcs = re.findall(r'<script src="([^"]+)"></script>', html)
    for rel in js_srcs:
        js = read(rel)
        if rel.endswith("agents.js"):
            def to_uri(m):
                fp = os.path.join(base, "assets", m.group(1) + ".png")
                if not os.path.exists(fp):
                    return m.group(0)
                b = base64.b64encode(open(fp, "rb").read()).decode("ascii")
                return '"data:image/png;base64,' + b + '"'
            js = re.sub(r'"assets/([A-Za-z0-9_]+)\.png"', to_uri, js)
        js = js.replace("</script", "<\\/script")
        html = html.replace(f'<script src="{rel}"></script>', "<script>\n" + js + "\n</script>")

    out = a.output if os.path.isabs(a.output) else os.path.join(base, a.output)
    open(out, "w", encoding="utf-8").write(html)
    print("已生成：", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
