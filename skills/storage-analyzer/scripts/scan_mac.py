#!/usr/bin/env python3
"""
macOS Storage Scanner - READ-ONLY (storage-analyzer skill, mac adaptation)
只做扫描/统计/列目录/读元信息。不删除、不移动、不写入被扫描目录。
输出 JSON 到 stdout（由调用方重定向到工作区文件）。
"""
import os
import sys
import json
import time
import shutil
import subprocess
from pathlib import Path

HOME = os.path.expanduser("~")


def human(n):
    if n is None:
        return "n/a"
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024.0
    return f"{n:.1f} PB"


def du_kb(path, depth=1):
    """Return list of (size_kb, path) via `du`. Read-only."""
    if not os.path.exists(path):
        return []
    try:
        out = subprocess.run(
            ["du", "-k", "-x", "-d", str(depth), path],
            capture_output=True, text=True, timeout=1800,
        ).stdout
    except Exception as e:
        print(f"  ! du failed {path}: {e}", file=sys.stderr)
        return []
    rows = []
    for line in out.splitlines():
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        try:
            rows.append((int(parts[0]), parts[1]))
        except ValueError:
            continue
    return rows


def entry(path, size_kb, category, note=""):
    return {
        "path": path,
        "size_kb": size_kb,
        "size_bytes": size_kb * 1024,
        "size_human": human(size_kb * 1024),
        "category": category,
        "note": note,
    }


def scan_tree(path, category, top=25, depth=1, min_kb=50 * 1024):
    """Scan one root, return children sorted desc (excluding the root line)."""
    rows = du_kb(path, depth)
    if not rows:
        return None, []
    rows.sort(key=lambda r: r[0], reverse=True)
    root = rows[0]
    kids = [entry(p, s, category) for s, p in rows[1:] if s >= min_kb]
    kids = kids[:top]
    return entry(path, root[0], category), kids


def main():
    t0 = time.time()
    result = {"scan_time": time.strftime("%Y-%m-%d %H:%M:%S"), "home": HOME}
    log = lambda m: print(m, file=sys.stderr, flush=True)

    # --- disk / volume overview ---
    log("[1/8] 卷与容器信息 ...")
    try:
        st = os.statvfs("/")
        total = st.f_blocks * st.f_frsize
        free = st.f_bavail * st.f_frsize
        result["disk"] = {
            "total_bytes": total, "free_bytes": free, "used_bytes": total - free,
            "total_human": human(total), "free_human": human(free),
            "used_human": human(total - free),
            "used_pct": round((total - free) / total * 100, 1),
        }
    except Exception as e:
        result["disk"] = None
        log(f"  ! statvfs: {e}")
    for cmd, key in [
        (["diskutil", "apfs", "list"], "apfs_list_raw"),
        (["tmutil", "listlocalsnapshots", "/"], "local_snapshots_raw"),
    ]:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            result[key] = r.stdout.strip()
        except Exception as e:
            result[key] = f"error: {e}"

    # --- home top level ---
    log("[2/8] ~/ 一级目录 ...")
    e, kids = scan_tree(HOME, "home_top", top=30, depth=1, min_kb=10 * 1024)
    result["home_top"] = {"root": e, "children": kids}

    # --- targeted roots ---
    targets = [
        ("[3/8] ~/Library/Caches", "~/Library/Caches", "cache", 30),
        ("[4/8] ~/Library/Developer", "~/Library/Developer", "dev", 20),
        ("[5/8] ~/Library/Application Support", "~/Library/Application Support", "appsupport", 30),
        ("[6/8] ~/Library/Containers", "~/Library/Containers", "container", 25),
        ("[6/8] ~/Library/Group Containers", "~/Library/Group Containers", "group_container", 15),
        ("[7/8] /Applications", "/Applications", "app", 25),
        ("[8/8] /private/var/folders", "/private/var/folders", "temp", 8),
        ("[8/8] /Library/Caches", "/Library/Caches", "cache", 15),
        ("[8/8] /Library/Application Support", "/Library/Application Support", "appsupport", 15),
        ("[8/8] /Users/Shared", "/Users/Shared", "shared", 15),
        ("[8/8] ~/.Trash", "~/.Trash", "trash", 5),
        ("[8/8] ~/Downloads", "~/Downloads", "user", 20),
    ]
    result["sections"] = []
    for label, raw, cat, top in targets:
        path = os.path.expanduser(raw)
        log(f"{label}: {path}")
        e, kids = scan_tree(path, cat, top=top, depth=1, min_kb=20 * 1024)
        if e:
            result["sections"].append({"name": os.path.basename(path.rstrip("/")), **{"root": e, "children": kids}})

    # --- big files across home (>= 500MB) ---
    log("[*] 大文件扫描 (>=500MB, 全 home, 可能较慢) ...")
    big = []
    try:
        r = subprocess.run(
            ["find", HOME, "-xdev", "-type", "f", "-size", "+400M",
             "-not", "-path", "*/.Trash/*", "-print"],
            capture_output=True, text=True, timeout=1800,
        )
        paths = r.stdout.splitlines()
        for p in filter(None, paths):
            try:
                s = os.path.getsize(p)
            except OSError:
                continue
            big.append({"path": p, "size_bytes": s, "size_human": human(s)})
    except Exception as e:
        log(f"  ! find: {e}")
    big.sort(key=lambda x: x["size_bytes"], reverse=True)
    result["large_files"] = big[:60]

    # --- node_modules / caches footprint ---
    log("[*] 开发缓存点统计 ...")
    dev_hits = []
    for name, path in [
        ("npm cache", os.path.expanduser("~/.npm/_cacache")),
        ("yarn cache", os.path.expanduser("~/Library/Caches/Yarn")),
        ("pnpm store", os.path.expanduser("~/Library/pnpm")),
        ("pip cache", os.path.expanduser("~/Library/Caches/pip")),
        ("Homebrew cache", os.path.expanduser("~/Library/Caches/Homebrew")),
        ("Gradle", os.path.expanduser("~/.gradle")),
        ("Maven", os.path.expanduser("~/.m2")),
        ("Docker Desktop", os.path.expanduser("~/Library/Containers/com.docker.docker")),
        ("Xcode iOS DeviceSupport", os.path.expanduser("~/Library/Developer/Xcode/iOS DeviceSupport")),
        ("Xcode DerivedData", os.path.expanduser("~/Library/Developer/Xcode/DerivedData")),
        ("CoreSimulator", os.path.expanduser("~/Library/Developer/CoreSimulator")),
        ("conda pkgs", os.path.expanduser("~/miniconda3/pkgs")),
        ("uv cache", os.path.expanduser("~/Library/Caches/uv")),
        ("huggingface", os.path.expanduser("~/.cache/huggingface")),
        ("Ollama models", os.path.expanduser("~/.ollama/models")),
        ("LM Studio", os.path.expanduser("~/.cache/lm-studio")),
        ("~/.cache", os.path.expanduser("~/.cache")),
        ("~/Movies/JianyingPro", os.path.expanduser("~/Movies/JianyingPro")),
        ("WeChat files", os.path.expanduser("~/Library/Containers/com.tencent.xinWeChat")),
        ("iCloud Drive", os.path.expanduser("~/Library/Mobile Documents")),
    ]:
        if not os.path.exists(path):
            continue
        rows = du_kb(path, 0)
        size = rows[0][0] if rows else 0
        if size > 5 * 1024:
            dev_hits.append(entry(path, size, "probe", name))
    dev_hits.sort(key=lambda x: x["size_kb"], reverse=True)
    result["probes"] = dev_hits

    # node_modules totals (single find pass, bounded)
    log("[*] node_modules 汇总 ...")
    nm_bytes = 0
    nm_count = 0
    try:
        r = subprocess.run(
            ["find", HOME, "-x", "-type", "d", "-name", "node_modules", "-prune", "-print0"],
            capture_output=True, text=True, timeout=1800,
        )
        for p in filter(None, r.stdout.split("\0")):
            nm_count += 1
            rows = du_kb(p, 0)
            if rows:
                nm_bytes += rows[0][0] * 1024
    except Exception as e:
        log(f"  ! node_modules: {e}")
    result["node_modules"] = {
        "count": nm_count, "size_bytes": nm_bytes, "size_human": human(nm_bytes),
    }

    result["elapsed_sec"] = round(time.time() - t0, 1)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=1)
    log(f"完成，耗时 {result['elapsed_sec']}s")


if __name__ == "__main__":
    main()
