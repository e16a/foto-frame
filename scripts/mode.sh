#!/usr/bin/env bash
# mode.sh photo|night|auto
#
#   photo  相册模式（亮度取 FOTO_BRIGHTNESS_DAY）
#   night  夜间时钟（亮度取 FOTO_BRIGHTNESS_NIGHT）
#   auto   按当前时间自己维持显示模式（幂等）。由 refresh.sh 每分钟调用，
#          所以到点切换不用改 crontab。
#
# 某一天想临时把入夜推后，写一行到 night-mode-oneoff.txt：
#
#     YYYY-MM-DD|HH:MM
#
# 那天 21:00 的 `mode.sh night` 会拒绝提前切换，改由 auto 到点再切；
# 日期一过自动失效 —— 不用改 crontab，也不用记得改回来。
# 典型场景：那天要一起看相册，或者有生日卡窗口要跑满。
#
# auto 只在 18:00-23:59 管事，窗口外直接退出；否则凌晨它会按
# "今天还没到 21:00" 把屏点亮回来。
set -uo pipefail
. "$(dirname "$0")/_lib.sh"

ONEOFF="$ROOT/night-mode-oneoff.txt"
TARGET_HOUR="${FOTO_NIGHT_HOUR:-21}"
MODE="${1:-photo}"

target_for_today() {
    local t=""
    if [ -f "$ONEOFF" ]; then
        t=$(sed -n "s/^$(date +%F)[[:space:]]*|[[:space:]]*\([0-2][0-9]:[0-5][0-9]\).*/\1/p" "$ONEOFF" | head -1)
    fi
    printf '%s' "${t:-$(printf '%02d:00' "$((10#$TARGET_HOUR))")}"
}

cur_mode() {
    sed -n 's/.*"mode"[[:space:]]*:[[:space:]]*"\([a-z]*\)".*/\1/p' "$ROOT/status/display.json" 2>/dev/null | head -1
}

set_mode() {
    local mode="$1" bright="$2"
    mkdir -p "$ROOT/status"
    printf '{\n  "mode": "%s",\n  "brightness": %s,\n  "updated": %s\n}\n' \
        "$mode" "$bright" "$(date +%s)" > "$ROOT/status/display.json"
    set_brightness "$bright" >/dev/null
    echo "family-frame: mode=$mode brightness=$bright"
}

NOW_MIN=$(to_min "$(date +%H:%M)")
TARGET_MIN=$(to_min "$(target_for_today)")

case "$MODE" in
  photo) set_mode photo "$FOTO_BRIGHTNESS_DAY" ;;
  night)
    if [ "$NOW_MIN" -lt "$TARGET_MIN" ]; then
        default_h=$(printf '%02d:00' "$((10#$TARGET_HOUR))")
        if [ "$(target_for_today)" != "$default_h" ]; then
            echo "family-frame: 入夜被推迟到 $(target_for_today)（night-mode-oneoff.txt），先不切"
        else
            echo "family-frame: 还没到入夜时间 $(target_for_today)，先不切"
        fi
        exit 0
    fi
    set_mode night "$FOTO_BRIGHTNESS_NIGHT"
    ;;
  auto)
    H=$(date +%H); H=$((10#$H))
    [ "$H" -ge 18 ] || exit 0
    if [ "$NOW_MIN" -ge "$TARGET_MIN" ]; then
        [ "$(cur_mode)" != "night" ] && set_mode night "$FOTO_BRIGHTNESS_NIGHT"
    else
        [ "$(cur_mode)" = "night" ] && set_mode photo "$FOTO_BRIGHTNESS_DAY"
    fi
    exit 0
    ;;
  *)
    echo "用法: mode.sh photo|night|auto" >&2
    exit 1
    ;;
esac
