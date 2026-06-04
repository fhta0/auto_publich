#!/usr/bin/env python3
"""
老歌公众号 - 歌曲索引库
数据存储在 data/ 目录下的 CSV 文件中，代码只负责逻辑。

百度云目录:
  /音乐/MV合集/经典老歌合集          → data/classic_songs.csv
  /音乐/MV合集/8090后怀旧MV/6-80后  → data/artists_80s.csv
  /音乐/MV合集/8090后怀旧MV/5-90后  → data/artists_90s.csv
  /音乐/MV合集/高清版音乐mv/1080p    → data/hd_songs.csv
"""

import csv
import os
from datetime import datetime

# ============================================================
# 数据目录
# ============================================================
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def _read_csv(filename, encoding="utf-8-sig"):
    """读取 CSV 文件，跳过 # 开头的注释行"""
    path = os.path.join(DATA_DIR, filename)
    rows = []
    with open(path, encoding=encoding) as f:
        # 过滤注释行
        lines = [l for l in f if not l.startswith("#")]
        reader = csv.DictReader(lines)
        for row in reader:
            # 清理空白
            rows.append({k.strip(): v.strip() for k, v in row.items()})
    return rows


# ============================================================
# 经典老歌合集 (50首, 已下载)
# ============================================================
def load_classic_songs():
    rows = _read_csv("classic_songs.csv")
    return [(r["artist"], r["song"]) for r in rows if r["downloaded"] == "是"]


LOCAL_CLASSIC = load_classic_songs()

# ============================================================
# 高清版音乐MV (已下载)
# ============================================================
def load_hd_songs():
    rows = _read_csv("hd_songs.csv")
    return [(r["artist"], r["song"]) for r in rows if r["downloaded"] == "是"]


LOCAL_HD = load_hd_songs()

# ============================================================
# 80后怀旧歌手
# ============================================================
def load_artists_80s():
    rows = _read_csv("artists_80s.csv")
    result = {}
    for r in rows:
        songs = [s for s in r.get("songs", "").split(";") if s]
        result[r["artist"]] = {
            "count": int(r.get("song_count", 0)),
            "hits": songs,
        }
    return result


ARTISTS_80S = load_artists_80s()

# ============================================================
# 90后怀旧歌手 (尚未遍历具体歌曲)
# ============================================================
def load_artists_90s():
    rows = _read_csv("artists_90s.csv")
    return [r["artist"] for r in rows if r["artist"]]


ARTISTS_90S = load_artists_90s()

# ============================================================
# 主题标签系统
# ============================================================
TAGS = {
    "青春": ["同桌的你", "童年", "恋曲1990", "窗外", "江南", "单身情歌", "茶山情歌",
             "十七岁的雨季", "那些花儿"],
    "怀旧": [],
    "亲情": ["家乡", "流浪歌", "九月九的酒", "你在他乡还好吗", "常回家看看",
             "父亲", "母亲", "当你老了", "时间都去哪了"],
    "爱情": ["甜蜜蜜", "月亮代表我的心", "我只在乎你", "喜欢你", "心太软",
             "九百九十九朵玫瑰", "真的好想你", "风中有朵雨做的云", "吻别",
             "爱一个人好难", "知心爱人", "千纸鹤"],
    "人生": ["再回首", "明天你是否依然爱我", "爱一个人好难", "一笑而过",
             "山丘", "凡人歌", "真心英雄", "突然的自我"],
    "乡愁": ["流浪歌", "九月九的酒", "家乡", "你在他乡还好吗", "弯弯的月亮",
             "大海"],
    "中年": ["再回首", "味道", "明天你是否依然爱我", "山丘", "凡人歌", "给自己的歌"],
    "毕业": ["同桌的你", "祝福", "再见", "那些花儿", "祝你一路顺风", "外面的世界"],
    "童年": ["童年", "摇太阳", "外婆的澎湖湾", "让我们荡起双桨"],
    "励志": ["海阔天空", "光辉岁月", "真心英雄", "隐形的翅膀", "我是一只小小鸟"],
    "友情": ["朋友", "祝福", "千千阙歌", "有没有一首歌会让你想起我"],
    "金曲": ["千千阙歌", "吻别", "月亮代表我的心", "甜蜜蜜", "祝福"],
}

# ============================================================
# 季节/节日匹配
# ============================================================
EVENTS = {
    "春节": {"theme": "团圆/回家/乡愁", "songs": ["九月九的酒", "流浪歌", "家乡", "常回家看看"]},
    "元宵": {"theme": "团圆/灯火", "songs": []},
    "清明": {"theme": "思念/怀念", "songs": ["味道", "再回首", "明天你是否依然爱我"]},
    "端午": {"theme": "家国/乡愁", "songs": []},
    "高考/中考(6月)": {"theme": "青春/离别/祝福", "songs": ["同桌的你", "窗外", "祝福"]},
    "父亲节(6月)": {"theme": "父爱/感恩", "songs": []},
    "母亲节(5月)": {"theme": "母爱/感恩", "songs": ["家乡", "听妈妈讲那过去的事情"]},
    "七夕": {"theme": "爱情/思念", "songs": ["甜蜜蜜", "喜欢你", "爱一个人好难"]},
    "中秋": {"theme": "月亮/团圆/思乡", "songs": ["月亮代表我的心", "九月九的酒"]},
    "国庆": {"theme": "爱国/家乡", "songs": ["中华民谣", "大中国"]},
    "重阳": {"theme": "敬老/人生", "songs": ["再回首", "明天你是否依然爱我"]},
    "开学(9月)": {"theme": "校园/童年", "songs": ["童年", "同桌的你"]},
    "立春": {"theme": "新生/希望", "songs": ["春水流", "摇太阳"]},
    "立夏": {"theme": "繁盛/青春", "songs": ["乡间的小路", "童年"]},
    "立秋": {"theme": "收获/感怀", "songs": ["味道", "再回首"]},
    "立冬": {"theme": "温暖/回忆", "songs": ["你的眼神", "恰似你的温柔"]},
}

# ============================================================
# 已发布文章记录 (CSV 存储)
# ============================================================
PUBLISHED_FILE = os.path.join(DATA_DIR, "published.csv")


def load_published():
    if not os.path.exists(PUBLISHED_FILE):
        return []
    rows = _read_csv("published.csv")
    return [r for r in rows if r.get("song")]


PUBLISHED = load_published()


def add_published(song, artist, date, title, archetype=None):
    """添加已发布记录并写入 CSV"""
    import csv as _csv
    existed = False
    for p in PUBLISHED:
        if p["song"] == song and p["artist"] == artist and p["date"] == date:
            existed = True
            break
    if not existed:
        PUBLISHED.append({
            "song": song,
            "artist": artist,
            "date": date,
            "title": title,
            "archetype": str(archetype) if archetype else "",
        })
        _write_published_csv()


def _write_published_csv():
    import csv as _csv
    with open(PUBLISHED_FILE, "w", newline="", encoding="utf-8") as f:
        writer = _csv.DictWriter(f, fieldnames=["song", "artist", "date", "title", "archetype"])
        writer.writeheader()
        for p in PUBLISHED:
            writer.writerow(p)


# 初始化 published.csv（如果不存在）
if PUBLISHED and not os.path.exists(PUBLISHED_FILE):
    _write_published_csv()

# ============================================================
# 体例轮换
# ============================================================
ARCHETYPE_FILE = os.path.join(DATA_DIR, "archetype_history.csv")


def load_archetype_history():
    if not os.path.exists(ARCHETYPE_FILE):
        return []
    rows = _read_csv("archetype_history.csv")
    return [int(r["archetype"]) for r in rows if r.get("archetype")]


ARCHETYPE_HISTORY = load_archetype_history()


def add_archetype(archetype_id):
    """记录使用的体例"""
    import csv as _csv
    ARCHETYPE_HISTORY.append(archetype_id)
    with open(ARCHETYPE_FILE, "w", newline="", encoding="utf-8") as f:
        writer = _csv.DictWriter(f, fieldnames=["archetype"])
        writer.writeheader()
        for a in ARCHETYPE_HISTORY:
            writer.writerow({"archetype": str(a)})


ARCHETYPE_NAMES = {
    1: "对比体 (那时候 vs 如今)",
    2: "故事体 (人物故事驱动)",
    3: "创作幕后体 (歌曲背景故事)",
    4: "场景体 (一个瞬间/地方/时刻)",
    5: "歌词赏析体 (深度解读一句歌词)",
    6: "书信体 (给X的一封信)",
    7: "短评/微型散文体 (只写一个点)",
}


def get_available_archetypes():
    """获取当前可用的体例（排除最近2篇用过的）"""
    recent = ARCHETYPE_HISTORY[-2:] if len(ARCHETYPE_HISTORY) >= 2 else ARCHETYPE_HISTORY
    available = [i for i in range(1, 8) if i not in recent]
    return available, recent


def suggest_archetype(song_name, artist=""):
    """根据歌曲智能推荐体例"""
    available, recent = get_available_archetypes()

    golden = ["吻别", "祝福", "甜蜜蜜", "月亮代表我的心", "海阔天空", "童年",
              "同桌的你", "心太软", "朋友"]
    emotional = ["父亲", "母亲", "当你老了", "时间都去哪了", "酒干倘卖无",
                 "外面的世界", "祝你一路顺风"]
    lyrical = ["山丘", "凡人歌", "给自己的歌", "漂洋过海来看你", "爱的代价",
               "鬼迷心窍", "晚婚"]

    preferred = []
    if song_name in golden:
        preferred = [3, 5, 1]
    elif song_name in emotional:
        preferred = [6, 2, 4]
    elif song_name in lyrical:
        preferred = [5, 7, 1]

    for p in preferred:
        if p in available:
            return p

    return available[0] if available else 1

# ============================================================
# 百度云目录结构 (信息性)
# ============================================================
BAIDU_CLOUD_STRUCTURE = {
    "经典老歌合集": {
        "path": "/音乐/MV合集/经典老歌合集",
        "local_path": "/Volumes/sansung/mvs/经典老歌合集",
    },
    "8090后怀旧MV": {
        "path": "/音乐/MV合集/8090后怀旧MV（174G）",
        "subfolders": {
            "0-经典老歌": {"path": "/音乐/MV合集/8090后怀旧MV（174G）/0-经典老歌"},
            "1-国外金曲": {"path": "/音乐/MV合集/8090后怀旧MV（174G）/1-国外金曲"},
            "2-90后怀旧": {"path": "/音乐/MV合集/8090后怀旧MV（174G）/2-90后怀旧"},
            "3-网络歌曲": {"path": "/音乐/MV合集/8090后怀旧MV（174G）/3-网络歌曲"},
            "4-粤语经典": {"path": "/音乐/MV合集/8090后怀旧MV（174G）/4-粤语经典"},
            "5-90后怀旧歌手": {"path": "/音乐/MV合集/8090后怀旧MV（174G）/5-90后怀旧歌手"},
            "6-80后怀旧歌手": {"path": "/音乐/MV合集/8090后怀旧MV（174G）/6-80后怀旧歌手"},
            "7-其他": {"path": "/音乐/MV合集/8090后怀旧MV（174G）/7-其他"},
        },
    },
    "高清版音乐mv": {
        "path": "/音乐/MV合集/高清版音乐mv(119G)",
        "local_path": "/Volumes/sansung/mvs/高清版音乐mv(119G)",
    },
    "明星专辑系列4K": {
        "path": "/音乐/MV合集/明星专辑系列4K(55G)",
    },
}

# ============================================================
# 查询函数
# ============================================================
def find_song(artist=None, song=None):
    """查找歌曲"""
    results = []
    for a, s in LOCAL_CLASSIC:
        if artist and artist in a:
            results.append((a, s))
        if song and song in s:
            results.append((a, s))
    return results


def get_unpublished():
    """获取尚未发布的歌曲"""
    published_songs = {p["song"] for p in PUBLISHED}
    return [(a, s) for a, s in LOCAL_CLASSIC if s not in published_songs]


def match_event(event):
    """根据节日/事件匹配歌曲"""
    if event in EVENTS:
        return EVENTS[event]
    return None


def upcoming_events():
    """获取近期可用的节日/事件 (2026年)"""
    today = datetime.now()
    event_dates = {
        "高考(6月7-9日)": (6, 7),
        "中考(6月中旬)": (6, 15),
        "父亲节(6月21日)": (6, 21),
        "端午节(6月19日)": (6, 19),
        "夏至(6月21日)": (6, 21),
        "暑假(7月)": (7, 1),
        "七七事变": (7, 7),
        "建军节(8月1日)": (8, 1),
        "立秋(8月7日)": (8, 7),
        "七夕(8月29日)": (8, 29),
        "开学(9月1日)": (9, 1),
        "教师节(9月10日)": (9, 10),
        "中秋(10月4日)": (10, 4),
        "国庆(10月1日)": (10, 1),
        "重阳(10月18日)": (10, 18),
        "立冬(11月7日)": (11, 7),
        "冬至(12月21日)": (12, 21),
        "跨年(12月31日)": (12, 31),
    }
    upcoming = []
    for event, (m, d) in event_dates.items():
        event_date = datetime(today.year, m, d)
        days_away = (event_date - today).days
        if -3 <= days_away <= 60:
            upcoming.append((event, days_away))
    return sorted(upcoming, key=lambda x: x[1])


def suggest_for_event(event_name):
    """根据事件智能推荐歌曲"""
    keyword_map = {
        "高考": ["同桌的你", "窗外", "祝福", "那些花儿", "再见", "明天你好", "最初的梦想"],
        "中考": ["同桌的你", "童年", "蜗牛", "隐形的翅膀"],
        "父亲": ["父亲", "父亲写的散文诗", "酒干倘卖无", "当你老了"],
        "母亲": ["听妈妈的话", "世上只有妈妈好", "烛光里的妈妈", "鲁冰花"],
        "端午": ["离骚", "九歌"],
        "七夕": ["甜蜜蜜", "喜欢你", "月亮代表我的心", "知心爱人", "爱一个人好难", "千纸鹤"],
        "中秋": ["月亮代表我的心", "但愿人长久", "十五的月亮", "弯弯的月亮", "城里的月光"],
        "国庆": ["中华民谣", "我的中国心", "龙的传人", "大中国"],
        "开学": ["童年", "同桌的你", "校园的早晨", "读书郎"],
        "教师": ["每当我走过老师窗前", "长大后我就成了你"],
        "重阳": ["再回首", "常回家看看", "时间都去哪了", "父亲"],
        "立秋": ["味道", "再回首", "晚秋", "爱在深秋"],
        "冬至": ["大约在冬季", "飘雪", "你的眼神", "恰似你的温柔"],
        "跨年": ["明天会更好", "恋曲1990", "新年好"],
    }

    suggestions = []
    for keyword, songs in keyword_map.items():
        if keyword in event_name:
            suggestions.extend(songs)

    results = []
    for song in suggestions:
        for artist, local_song in LOCAL_CLASSIC:
            if song in local_song:
                results.append((artist, local_song))
    return results


def search_all(query):
    """在全部歌曲库中搜索"""
    results = []
    # 经典合集
    for a, s in LOCAL_CLASSIC:
        if query in a or query in s:
            results.append(("📀经典合集", a, s, "已下载"))
    # 高清本地
    for a, s in LOCAL_HD:
        if query in a or query in s:
            results.append(("🎬高清MV", a, s, "已下载"))
    # 百度云80后歌手
    for artist, info in ARTISTS_80S.items():
        if query in artist:
            for song in info["hits"]:
                results.append(("☁️百度云→80后→"+artist, artist, song, f"共{info['count']}首"))
        for s in info["hits"]:
            if query in s:
                results.append(("☁️百度云→80后→"+artist, artist, s, f"共{info['count']}首"))
    return results


def get_all_available():
    """获取所有可用的歌曲(去重,含百度云)"""
    seen = set()
    all_songs = []

    # 经典合集
    for a, s in LOCAL_CLASSIC:
        key = (a, s)
        if key not in seen:
            seen.add(key)
            all_songs.append(("📀经典合集", a, s, "已下载"))

    # 高清本地
    for a, s in LOCAL_HD:
        key = (a, s)
        if key not in seen:
            seen.add(key)
            all_songs.append(("🎬高清MV", a, s, "已下载"))

    # 80后歌手
    for artist, info in ARTISTS_80S.items():
        for s in info["hits"]:
            key = (artist, s)
            if key not in seen:
                seen.add(key)
                all_songs.append(("☁️80后→"+artist, artist, s, f"共{info['count']}首"))

    return all_songs


def print_status():
    """打印完整状态"""
    print("=" * 50)
    print("  老歌公众号 - 歌曲索引库")
    print("=" * 50)
    print(f"  📀 经典合集: {len(LOCAL_CLASSIC)} 首 (已下载)")
    print(f"  🎬 高清MV:   {len(LOCAL_HD)} 首 (已下载)")
    print(f"  ☁️ 80后歌手: {len(ARTISTS_80S)} 位艺术家")
    total_80s = sum(info['count'] for info in ARTISTS_80S.values())
    print(f"             ~{total_80s} 首歌")
    print(f"  ☁️ 90后歌手: {len(ARTISTS_90S)} 位艺术家 (待遍历)")
    print(f"  ✅ 已发布:   {len(PUBLISHED)} 篇")
    print()

    available, recent = get_available_archetypes()
    print("=== 体例轮换 ===")
    print(f"  最近使用: {[ARCHETYPE_NAMES[r] for r in recent]}")
    print(f"  当前可用: {[ARCHETYPE_NAMES[a] for a in available]}")
    print()

    print("=== 近期热点事件 ===")
    for event, days in upcoming_events():
        day_str = f"{days}天后" if days >= 0 else f"{-days}天前"
        suggestions = suggest_for_event(event)
        song_str = ", ".join([s for _, s in suggestions[:3]]) if suggestions else "待匹配"
        print(f"  📅 {event} ({day_str}) → {song_str}")
    print()

    print("=== 百度云目录 ===")
    print("  ☁️ 经典老歌合集          → data/classic_songs.csv")
    print("  ☁️ 8090后/6-80后歌手     → data/artists_80s.csv")
    print("  ☁️ 8090后/5-90后歌手     → data/artists_90s.csv")
    print("  ☁️ 高清版/1080p          → data/hd_songs.csv")
    print()

    all_avail = get_all_available()
    published_songs = {(p["artist"], p["song"]) for p in PUBLISHED}
    unpublished = [(src, a, s, e) for src, a, s, e in all_avail if (a, s) not in published_songs]
    print(f"  📊 总资源: {len(all_avail)} 首 | 已发表: {len(PUBLISHED)} 首 | 待写: {len(unpublished)} 首")


if __name__ == "__main__":
    print_status()
