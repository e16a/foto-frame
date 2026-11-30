#!/usr/bin/env python3
"""扫照片目录生成 status/manifest.json。

相册不需要数据库也不用手工登记：把图片丢进 photos/（可以按文件夹分），
下一个整分钟 refresh.sh 重建清单，屏上就开始滚动。
"""
import json
import os
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
PHOTO_DIR = ROOT / "photos"
VIDEO_DIR = ROOT / "videos"
STATUS_DIR = ROOT / "status"

PHOTO_OUT = STATUS_DIR / "manifest.json"
VIDEO_OUT = STATUS_DIR / "video_manifest.json"

image_exts = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

# 视频只收浏览器能直接播的容器。MOV 之类先转码，别指望 Chromium 认得。
video_exts = {".mp4", ".webm", ".m4v"}

# 按日程插播的卡片（生日卡、纪念日卡等）。
# 这个目录下的图片【不进日常轮播】—— 只有 schedule.txt 里命中
# 「当天日期 + 时间窗」的卡片才会被加进清单。
CARD_DIR = PHOTO_DIR / "cards"
CARD_SCHEDULE = CARD_DIR / "schedule.txt"

photos = []
videos = []
active_cards = []

# 照片递归扫描，方便按年份或人物分文件夹。
# 卡片目录由日程控制，跳过日常扫描。
for p in sorted(PHOTO_DIR.rglob("*")):
    if not (p.is_file() and p.suffix.lower() in image_exts):
        continue
    if CARD_DIR in p.parents:
        continue
    photos.append({
        "type": "image",
        "src": quote(p.relative_to(ROOT).as_posix()),
    })


def load_card_schedule(now):
    """返回当前时刻应当插播的卡片路径列表。

    日程文件每行：YYYY-MM-DD|HH:MM|HH:MM|文件名
    `#` 之后是注释，空行忽略。
    """
    if not CARD_SCHEDULE.is_file():
        return []

    today = now.strftime("%Y-%m-%d")
    minutes_now = now.hour * 60 + now.minute
    out = []

    for raw in CARD_SCHEDULE.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue

        parts = [x.strip() for x in line.split("|")]
        if len(parts) < 4:
            continue

        date_s, start_s, end_s, name = parts[0], parts[1], parts[2], parts[3]
        if date_s != today or not name:
            continue

        try:
            h1, m1 = (int(x) for x in start_s.split(":"))
            h2, m2 = (int(x) for x in end_s.split(":"))
        except ValueError:
            continue

        if h1 * 60 + m1 <= minutes_now < h2 * 60 + m2:
            p = CARD_DIR / name
            if p.is_file():
                out.append(p)

    return out


# 当前时间。测试时可用 FOTO_NOW="2026-10-16 08:00" 覆盖，避免改系统时钟。
env_now = os.environ.get("FOTO_NOW")
try:
    NOW = datetime.strptime(env_now, "%Y-%m-%d %H:%M") if env_now else datetime.now()
except ValueError:
    NOW = datetime.now()

# 卡片插播密度：每 N 张照片插一张卡。
#
# 为什么不能只是把卡片 append 进照片池：170 张照片、每张 18 秒 ≈ 一轮 51 分钟，
# 一张卡在池子里只占 0.6% 的屏幕时间 —— 从早看到晚很可能一次都没撞上。
# 所以按固定间隔插入，保证窗口内周期性可见：
#
#   N=1   一张照片一张卡交替（50% 是卡），生日当天用这个
#   N=4   平均每 72 秒露一次
#   N=10  平均每 3 分钟露一次
#
# 浏览器那边还会打乱顺序，所以实际间隔是忽密忽疏的，最长空档约为平均值的几倍。
CARD_EVERY_N_PHOTOS = max(1, int(os.environ.get("FOTO_CARD_EVERY", "4")))

card_items = []
for card in load_card_schedule(NOW):
    card_items.append({
        "type": "image",
        "src": quote(card.relative_to(ROOT).as_posix()),
        "card": True,
    })
    active_cards.append(card.name)

if card_items and photos:
    merged = []
    ci = 0
    for i, ph in enumerate(photos, start=1):
        merged.append(ph)
        if i % CARD_EVERY_N_PHOTOS == 0:
            merged.append(card_items[ci % len(card_items)])
            ci += 1
    photos = merged
else:
    photos.extend(card_items)

# 视频只扫第一层，避免 BACKUP / original 之类的子目录被带进轮播。
if VIDEO_DIR.is_dir():
    for p in sorted(VIDEO_DIR.iterdir()):
        if p.is_file() and p.suffix.lower() in video_exts:
            videos.append({
                "type": "video",
                "src": quote(p.relative_to(ROOT).as_posix()),
                "name": p.name,
            })

now = int(time.time())
STATUS_DIR.mkdir(parents=True, exist_ok=True)

PHOTO_OUT.write_text(
    json.dumps({"updated": now, "count": len(photos), "items": photos},
               ensure_ascii=False, indent=2),
    encoding="utf-8",
)
VIDEO_OUT.write_text(
    json.dumps({"updated": now, "count": len(videos), "items": videos},
               ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print(f"photos: {len(photos)} -> {PHOTO_OUT}")
if active_cards:
    print(f"cards in play: {len(active_cards)} -> {', '.join(active_cards)}")
print(f"videos: {len(videos)} -> {VIDEO_OUT}")
