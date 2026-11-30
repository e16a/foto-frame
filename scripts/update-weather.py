#!/usr/bin/env python3
"""拉一次当前天气写到 status/weather.json。

用 Open-Meteo 的免费接口，不需要 API key、不需要注册。
坐标从环境变量 FOTO_LAT / FOTO_LON 取（refresh.sh 会从 scripts/config.sh 传进来），
没给就用下面这组示例值。
"""
import json
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
import os

# 隐私边界：坐标离开设备前先降到 0.1° 精度（约 10 公里级别，东西向距离随纬度变化）。
# 原始坐标应放在被 Git 忽略的 scripts/config.local.sh 中；这里再做一次强制取整。
LAT = round(float(os.environ.get("FOTO_LAT") or "51.5074"), 1)
LON = round(float(os.environ.get("FOTO_LON") or "-0.1278"), 1)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "status" / "weather.json"


def code_to_text(code):
    """WMO 天气代码 -> 中文。要加自己的说法直接改这里。"""
    code = int(code)
    if code == 0:
        return "晴"
    if code in (1, 2, 3):
        return "多云"
    if code in (45, 48):
        return "雾"
    if 51 <= code <= 67:
        return "小雨"
    if 71 <= code <= 77:
        return "雪"
    if 80 <= code <= 82:
        return "阵雨"
    if code >= 95:
        return "雷雨"
    return "天气"


params = {
    "latitude": LAT,
    "longitude": LON,
    "current": "temperature_2m,weather_code,is_day",
    "timezone": "auto",
}

url = "https://api.open-meteo.com/v1/forecast?" + urlencode(params)

try:
    with urlopen(url, timeout=10) as r:
        data = json.loads(r.read().decode("utf-8"))

    cur = data.get("current", {})
    out = {
        "updated": int(time.time()),
        "temp": cur.get("temperature_2m", "--"),
        "code": cur.get("weather_code", 0),
        "text": code_to_text(cur.get("weather_code", 0)),
    }
except Exception as e:
    # 失败也写文件，带上 updated 时间戳：refresh.sh 看到"更新失败"会 5 分钟后再试。
    out = {
        "updated": int(time.time()),
        "temp": "--",
        "code": 0,
        "text": "天气更新失败",
        "error": str(e),
    }

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"weather: {out['temp']}°C {out['text']}")
