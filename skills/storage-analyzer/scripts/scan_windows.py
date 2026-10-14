#!/usr/bin/env python3
"""
Windows C: Drive Storage Scanner - Read-Only
Scans key directories and reports sizes. No modifications.
"""
import os
import sys
import json
import time
from pathlib import Path
from collections import defaultdict

def get_dir_size(path):
    """Get directory size recursively. Returns (total_bytes, file_count, dir_count)."""
    total = 0
    files = 0
    dirs = 0
    try:
        for entry in os.scandir(path):
            try:
                if entry.is_dir(follow_symlinks=False):
                    dirs += 1
                    s, f, d = get_dir_size(entry.path)
                    total += s
                    files += f
                    dirs += d
                elif entry.is_file(follow_symlinks=False):
                    total += entry.stat(follow_symlinks=False).st_size
                    files += 1
            except (PermissionError, OSError):
                pass
    except (PermissionError, OSError):
        pass
    return total, files, dirs

def get_file_size(path):
    """Get single file size."""
    try:
        return os.path.getsize(path)
    except (PermissionError, OSError):
        return 0

def format_size(size):
    """Format bytes to human readable."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} PB"

# Define scan targets
USER_PROFILE = os.environ.get('USERPROFILE', r'C:\Users\Administrator')
LOCAL_APPDATA = os.environ.get('LOCALAPPDATA', os.path.join(USER_PROFILE, 'AppData', 'Local'))
APPDATA_ROAMING = os.environ.get('APPDATA', os.path.join(USER_PROFILE, 'AppData', 'Roaming'))

# Key directories to scan with categories
SCAN_TARGETS = [
    # === User folders ===
    ("Downloads", os.path.join(USER_PROFILE, "Downloads"), "user"),
    ("Desktop", os.path.join(USER_PROFILE, "Desktop"), "user"),
    ("Documents", os.path.join(USER_PROFILE, "Documents"), "user"),
    ("Pictures", os.path.join(USER_PROFILE, "Pictures"), "user"),
    ("Videos", os.path.join(USER_PROFILE, "Videos"), "user"),
    ("Music", os.path.join(USER_PROFILE, "Music"), "user"),

    # === Temp files ===
    ("Windows Temp", r"C:\Windows\Temp", "temp"),
    ("User Temp", os.path.join(LOCAL_APPDATA, "Temp"), "temp"),

    # === Windows system ===
    ("Windows Update Cache", r"C:\Windows\SoftwareDistribution\Download", "cache"),
    ("Windows WinSxS", r"C:\Windows\WinSxS", "system"),
    ("Windows Installer", r"C:\Windows\Installer", "system"),
    ("Windows Logs", r"C:\Windows\Logs", "cache"),
    ("Prefetch", r"C:\Windows\Prefetch", "cache"),

    # === AppData Local ===
    ("AppData Local", LOCAL_APPDATA, "appdata"),

    # === AppData Roaming ===
    ("AppData Roaming", APPDATA_ROAMING, "appdata"),

    # === Program Files ===
    ("Program Files", r"C:\Program Files", "program"),
    ("Program Files (x86)", r"C:\Program Files (x86)", "program"),

    # === Dev caches ===
    ("npm cache", os.path.join(LOCAL_APPDATA, "npm-cache"), "dev_cache"),
    ("pip cache", os.path.join(LOCAL_APPDATA, "pip", "Cache"), "dev_cache"),
    ("yarn cache", os.path.join(LOCAL_APPDATA, "Yarn", "Cache"), "dev_cache"),
    (".workbuddy", os.path.join(USER_PROFILE, ".workbuddy"), "dev_cache"),
    ("WorkBuddy workspace", r"C:\Users\Administrator\WorkBuddy", "dev_cache"),

    # === System files ===
    ("Hibernation File", r"C:\hiberfil.sys", "system_file"),
    ("Page File", r"C:\pagefile.sys", "system_file"),
    ("Swap File", r"C:\swapfile.sys", "system_file"),
]

# Browser cache sub-paths
BROWSER_CACHE_PATHS = [
    ("Chrome Cache", os.path.join(LOCAL_APPDATA, "Google", "Chrome", "User Data")),
    ("Edge Cache", os.path.join(LOCAL_APPDATA, "Microsoft", "Edge", "User Data")),
    ("Firefox Profiles", os.path.join(APPDATA_ROAMING, "Mozilla", "Firefox", "Profiles")),
]

# Known large app data subdirs
APP_SUBDIRS = [
    ("Docker", os.path.join(LOCAL_APPDATA, "Docker")),
    ("WSL", os.path.join(LOCAL_APPDATA, "Packages"), "wsl"),
    ("Spotify", os.path.join(APPDATA_ROAMING, "Spotify")),
    ("Discord", os.path.join(APPDATA_ROAMING, "discord")),
    ("WeChat", os.path.join(USER_PROFILE, "Documents", "WeChat Files")),
    ("Tencent Files", os.path.join(USER_PROFILE, "Documents", "Tencent Files")),
]

def scan():
    results = []
    print("Starting C: drive scan (read-only)...\n", file=sys.stderr)

    # Scan main targets
    for name, path, category in SCAN_TARGETS:
        if not os.path.exists(path):
            continue
        print(f"  Scanning: {name} ({path})...", file=sys.stderr)
        if os.path.isfile(path):
            size = get_file_size(path)
            results.append({
                "name": name,
                "path": path,
                "category": category,
                "size_bytes": size,
                "size_human": format_size(size),
                "file_count": 1,
                "type": "file"
            })
        else:
            size, files, dirs = get_dir_size(path)
            results.append({
                "name": name,
                "path": path,
                "category": category,
                "size_bytes": size,
                "size_human": format_size(size),
                "file_count": files,
                "dir_count": dirs,
                "type": "dir"
            })

    # Scan browser caches
    for name, path in BROWSER_CACHE_PATHS:
        if not os.path.exists(path):
            continue
        print(f"  Scanning: {name} ({path})...", file=sys.stderr)
        size, files, dirs = get_dir_size(path)
        results.append({
            "name": name,
            "path": path,
            "category": "browser",
            "size_bytes": size,
            "size_human": format_size(size),
            "file_count": files,
            "dir_count": dirs,
            "type": "dir"
        })

    # Scan known app subdirs
    for item in APP_SUBDIRS:
        name, path = item[0], item[1]
        if not os.path.exists(path):
            continue
        print(f"  Scanning: {name} ({path})...", file=sys.stderr)
        size, files, dirs = get_dir_size(path)
        results.append({
            "name": name,
            "path": path,
            "category": "app",
            "size_bytes": size,
            "size_human": format_size(size),
            "file_count": files,
            "dir_count": dirs,
            "type": "dir"
        })

    # Scan AppData Local subdirectories (top-level only, for breakdown)
    appdata_local_subs = []
    if os.path.exists(LOCAL_APPDATA):
        print(f"  Scanning: AppData\\Local subdirectories...", file=sys.stderr)
        try:
            for entry in os.scandir(LOCAL_APPDATA):
                if entry.is_dir(follow_symlinks=False):
                    size, files, dirs = get_dir_size(entry.path)
                    if size > 50 * 1024 * 1024:  # Only report > 50MB
                        appdata_local_subs.append({
                            "name": f"AppData\\Local\\{entry.name}",
                            "path": entry.path,
                            "category": "appdata_sub",
                            "size_bytes": size,
                            "size_human": format_size(size),
                            "file_count": files,
                            "dir_count": dirs,
                            "type": "dir"
                        })
        except (PermissionError, OSError):
            pass

    # Sort appdata subs by size
    appdata_local_subs.sort(key=lambda x: x["size_bytes"], reverse=True)

    # Scan for large individual files in Downloads
    large_files = []
    downloads_path = os.path.join(USER_PROFILE, "Downloads")
    if os.path.exists(downloads_path):
        print(f"  Scanning: Large files in Downloads...", file=sys.stderr)
        for root, dirs, files in os.walk(downloads_path):
            for f in files:
                try:
                    fp = os.path.join(root, f)
                    size = os.path.getsize(fp)
                    if size > 100 * 1024 * 1024:  # > 100MB
                        large_files.append({
                            "name": f,
                            "path": fp,
                            "size_bytes": size,
                            "size_human": format_size(size),
                        })
                except (PermissionError, OSError):
                    pass
    large_files.sort(key=lambda x: x["size_bytes"], reverse=True)

    # Get disk usage
    import shutil
    try:
        disk = shutil.disk_usage('C:\\')
        disk_info = {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "total_human": format_size(disk.total),
            "used_human": format_size(disk.used),
            "free_human": format_size(disk.free),
            "used_pct": round(disk.used / disk.total * 100, 1),
        }
    except Exception:
        disk_info = None

    # Sort results by size
    results.sort(key=lambda x: x["size_bytes"], reverse=True)

    output = {
        "scan_time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "disk_info": disk_info,
        "main_targets": results,
        "appdata_local_subs": appdata_local_subs[:20],
        "large_files_downloads": large_files[:20],
    }

    return output

if __name__ == "__main__":
    result = scan()
    print(json.dumps(result, indent=2, ensure_ascii=False))
