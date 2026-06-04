#!/usr/bin/env python3
"""
老歌公众号 - 百度云视频下载工具
使用 bypy 从百度云下载歌曲MV到本地

用法:
  python3 download.py 张学友 祝福          # 下载指定歌曲
  python3 download.py --check 张学友 祝福  # 仅检查是否存在
  python3 download.py --list 张学友        # 列出某歌手的所有文件
"""

import os
import re
import sys
import subprocess

BYPY = "/Users/fuhaitao/Library/Python/3.9/bin/bypy"
LOCAL_BASE = os.path.expanduser("~/Downloads/mvs")

# 百度云目录 → 本地目录 映射
# bypy 路径相对于 /apps/bypy/ (即百度网盘「我的应用数据→bypy」)
PATH_MAP = {
    "classic": {
        "remote": "MV合集/经典老歌合集",
        "local": os.path.join(LOCAL_BASE, "经典老歌合集"),
        "csv": "classic_songs.csv",
    },
    "hd": {
        "remote": "MV合集/高清版音乐mv(119G)/1080p 141首",
        "local": os.path.join(LOCAL_BASE, "高清版音乐mv(119G)/1080p 141首"),
        "csv": "hd_songs.csv",
    },
    "80s": {
        "remote": "MV合集/8090后怀旧MV（174G）/6-80后怀旧歌手",
        "local": os.path.join(LOCAL_BASE, "8090后怀旧MV/6-80后怀旧歌手"),
        "csv": "artists_80s.csv",
    },
    "90s": {
        "remote": "MV合集/8090后怀旧MV（174G）/5-90后怀旧歌手",
        "local": os.path.join(LOCAL_BASE, "8090后怀旧MV/5-90后怀旧歌手"),
        "csv": "artists_90s.csv",
    },
}


def run_bypy(args, timeout=120):
    """运行 bypy 命令"""
    cmd = [BYPY] + args
    env = os.environ.copy()
    env["TMPDIR"] = os.path.expanduser("~/.claude/tmp")
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
    return result.stdout, result.stderr, result.returncode


def find_song_source(artist, song):
    """查找歌曲在哪个百度云目录"""
    import csv
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

    # 先检查经典合集 (通常已下载，但仍可查找)
    with open(os.path.join(data_dir, "classic_songs.csv"), encoding="utf-8-sig") as f:
        lines = [l for l in f if not l.startswith("#")]
        reader = csv.DictReader(lines)
        for row in reader:
            if row["artist"] == artist and row["song"] == song:
                return "classic", row

    # 检查高清
    with open(os.path.join(data_dir, "hd_songs.csv"), encoding="utf-8-sig") as f:
        lines = [l for l in f if not l.startswith("#")]
        reader = csv.DictReader(lines)
        for row in reader:
            if row["artist"] == artist and row["song"] == song:
                return "hd", row

    # 检查80后歌手
    with open(os.path.join(data_dir, "artists_80s.csv"), encoding="utf-8-sig") as f:
        lines = [l for l in f if not l.startswith("#")]
        reader = csv.DictReader(lines)
        for row in reader:
            if row["artist"] == artist:
                songs = [s.strip() for s in row.get("songs", "").split(";") if s.strip()]
                if song in songs:
                    return "80s", row

    # 检查90后歌手
    with open(os.path.join(data_dir, "artists_90s.csv"), encoding="utf-8-sig") as f:
        lines = [l for l in f if not l.startswith("#")]
        reader = csv.DictReader(lines)
        for row in reader:
            if row["artist"] == artist:
                return "90s", row

    return None, None


def check_local(artist, song):
    """检查本地是否已有视频文件"""
    source, _ = find_song_source(artist, song)
    if not source:
        return None

    local_dir = PATH_MAP[source]["local"]
    if not os.path.isdir(local_dir):
        return None

    # 如果是80s/90s，需要进入歌手子目录
    if source in ("80s", "90s"):
        local_dir = os.path.join(local_dir, artist)

    if not os.path.isdir(local_dir):
        return None

    # 搜索匹配的文件
    try:
        for fname in os.listdir(local_dir):
            if song in fname and fname.lower().endswith(('.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.ts')):
                return os.path.join(local_dir, fname)
    except PermissionError:
        # macOS 外部磁盘权限问题
        print(f"  ⚠️ 无权限访问本地目录: {local_dir}")
        return None

    return None


def list_remote(artist=None, song=None):
    """列出百度云远程文件"""
    source, info = find_song_source(artist, song) if artist and song else (None, None)

    if not source:
        # 尝试列出所有可能的目录
        results = {}
        for key, pm in PATH_MAP.items():
            remote_dir = pm["remote"]
            print(f"正在列出: {remote_dir}")
            stdout, stderr, rc = run_bypy(["list", remote_dir])
            if rc == 0:
                results[key] = stdout
            else:
                results[key] = f"ERROR: {stderr}"
        return results

    remote_dir = PATH_MAP[source]["remote"]
    if source in ("80s", "90s"):
        remote_dir = f"{remote_dir}/{artist}"

    print(f"列出: {remote_dir}")
    stdout, stderr, rc = run_bypy(["list", remote_dir])
    if rc != 0:
        print(f"错误: {stderr}")
        return None
    return stdout


def find_remote_file(artist, song):
    """在百度云上查找歌曲的远程文件路径"""
    source, info = find_song_source(artist, song)
    if not source:
        print(f"未找到歌曲: {artist} - {song}")
        return None

    remote_dir = PATH_MAP[source]["remote"]
    if source in ("80s", "90s"):
        remote_dir = f"{remote_dir}/{artist}"

    print(f"搜索: {remote_dir}")
    stdout, stderr, rc = run_bypy(["list", remote_dir])
    if rc != 0:
        print(f"列出目录失败: {stderr}")
        return None

    # 在文件列表中匹配歌曲名
    for line in stdout.split("\n"):
        if song in line:
            # bypy list 输出格式: <type> <path> <size> <time>
            parts = line.strip().split()
            if len(parts) >= 2:
                filename = parts[-1]  # 通常是最后一个字段
                if not filename.startswith("/"):
                    # 取最后一个足够长的部分
                    for p in reversed(parts):
                        if len(p) > 4 and "." in p:
                            filename = p
                            break
                return f"{remote_dir}/{filename}"

    # 尝试列出完整路径
    print(f"精确匹配失败，列出所有文件...")
    for line in stdout.split("\n"):
        print(f"  {line}")

    return None


def download(artist, song, target_dir=None):
    """下载歌曲MV"""
    # 1. 先检查本地
    local_file = check_local(artist, song)
    if local_file:
        print(f"✅ 本地已有: {local_file}")
        return local_file

    # 2. 在百度云中查找
    source, info = find_song_source(artist, song)
    if not source:
        print(f"❌ 未在歌曲库中找到: {artist} - {song}")
        return None

    # 3. 确定下载路径
    remote_dir = PATH_MAP[source]["remote"]
    if source in ("80s", "90s"):
        remote_dir = f"{remote_dir}/{artist}"

    # 本地目标目录
    if not target_dir:
        target_dir = PATH_MAP[source]["local"]
        if source in ("80s", "90s"):
            target_dir = os.path.join(target_dir, artist)

    os.makedirs(target_dir, exist_ok=True)

    # 4. 尝试通过 song 名称匹配远程文件并下载
    print(f"📥 下载: {artist} - {song}")
    print(f"   远程: {remote_dir}")
    print(f"   本地: {target_dir}")

    # 先列出远程文件找精确文件名
    stdout, stderr, rc = run_bypy(["list", remote_dir])
    if rc != 0:
        print(f"❌ 列出目录失败: {stderr}")
        return None

    remote_file = None
    for line in stdout.split("\n"):
        if song in line:
            parts = line.strip().split()
            for p in reversed(parts):
                if "." in p and len(p) > 4:
                    remote_file = p
                    break
            if remote_file:
                break

    if not remote_file:
        print(f"❌ 在远程目录中未找到包含'{song}'的文件")
        print(f"远程目录内容:")
        for line in stdout.split("\n")[:20]:
            print(f"  {line}")
        return None

    remote_path = f"{remote_dir}/{remote_file}"

    # 5. 下载
    print(f"   远程文件: {remote_path}")
    stdout, stderr, rc = run_bypy(["download", remote_path, target_dir], timeout=600)
    if rc != 0:
        print(f"❌ 下载失败: {stderr}")
        return None

    # 6. 确认下载结果
    local_file = check_local(artist, song)
    if local_file:
        size_mb = os.path.getsize(local_file) / (1024 * 1024)
        print(f"✅ 下载完成: {local_file} ({size_mb:.1f}MB)")
        return local_file
    else:
        print(f"⚠️ 下载命令完成但未找到本地文件，检查 {target_dir}")
        return None


def download_for_article(artist, song):
    """为文章发布下载视频 - 友好的输出格式"""
    print(f"\n{'='*50}")
    print(f"  下载: {artist} - {song}")
    print(f"{'='*50}")

    local = check_local(artist, song)
    if local:
        size_mb = os.path.getsize(local) / (1024 * 1024)
        print(f"  ✅ 本地已有 ({size_mb:.1f}MB): {os.path.basename(local)}")
        return local

    result = download(artist, song)
    if result:
        print(f"\n  本地路径: {result}")
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="老歌MV下载工具")
    parser.add_argument("artist", nargs="?", help="歌手名")
    parser.add_argument("song", nargs="?", help="歌曲名")
    parser.add_argument("--check", action="store_true", help="仅检查本地是否存在")
    parser.add_argument("--list", action="store_true", help="列出远程目录")
    parser.add_argument("--list-artist", action="store_true", help="列出某歌手的所有文件")

    args = parser.parse_args()

    if args.list:
        if args.artist:
            source, _ = find_song_source(args.artist, "")
            if source:
                remote = PATH_MAP[source]["remote"]
                if source in ("80s", "90s"):
                    remote = f"{remote}/{args.artist}"
                stdout, _, _ = run_bypy(["list", remote])
                print(stdout)
            else:
                print(f"未找到歌手: {args.artist}")
        else:
            print("请指定歌手名")

    elif args.check and args.artist and args.song:
        local = check_local(args.artist, args.song)
        if local:
            print(f"✅ {local}")
        else:
            print("❌ 本地没有")

    elif args.artist and args.song:
        download_for_article(args.artist, args.song)

    else:
        parser.print_help()
