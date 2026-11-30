#!/usr/bin/env bash
# 每分钟跑一次（crontab 里那行 `* * * * *`）。做三件事：
#   1. 重建 status/manifest.json —— 新丢进 photos/ 的图一分钟内出现在屏上
#   2. 天气：一小时刷一次就够，按 weather.json 里的 updated 时间戳节流
#   3. 调 mode.sh auto 维持白天/夜间（幂等）
#
# 失败不要紧：下一分钟还会再来一次。所以这里不做 set -e。
set -uo pipefail
. "$(dirname "$0")/_lib.sh"

mkdir -p "$ROOT/logs"
LOG="$ROOT/logs/refresh.log"

# 日志轮转。这个脚本每分钟写一段，不轮转会无限长（实测跑一年能到几十 MB）。
MAX_LOG_BYTES=5242880
if [ -f "$LOG" ] && [ "$(stat -c %s "$LOG" 2>/dev/null || echo 0)" -gt "$MAX_LOG_BYTES" ]; then
    mv -f "$LOG" "$LOG.1"
fi

{
    echo "==== $(date '+%F %T') refresh ===="

    python3 "$ROOT/scripts/make-manifest.py" || echo "manifest: 失败"

    # 天气节流：正常每小时一次；上次失败就 5 分钟后重试，
    # 免得"天气更新失败"在屏上挂一小时。
    WEATHER_JSON="$ROOT/status/weather.json"
    NOW_TS=$(date +%s)
    LAST_TS=$(sed -n 's/.*"updated":[[:space:]]*\([0-9]\{1,\}\).*/\1/p' "$WEATHER_JSON" 2>/dev/null | head -1)
    LAST_TS=${LAST_TS:-0}
    AGE=$((NOW_TS - LAST_TS))

    if grep -q '更新失败' "$WEATHER_JSON" 2>/dev/null; then
        WEATHER_EVERY=300
    else
        WEATHER_EVERY=3600
    fi

    if [ "$AGE" -ge "$WEATHER_EVERY" ]; then
        echo "weather: 拉取（距上次 ${AGE}s）"
        FOTO_LAT="$FOTO_LAT" FOTO_LON="$FOTO_LON" \
            python3 "$ROOT/scripts/update-weather.py" || echo "weather: 失败"
    fi

    "$ROOT/scripts/mode.sh" auto || echo "mode auto: 失败"

    echo "done"
} >> "$LOG" 2>&1
