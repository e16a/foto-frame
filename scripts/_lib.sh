#!/usr/bin/env bash
# 所有脚本的公共部分：定位项目根目录、读配置、写亮度。
# 任何绝对路径都不写死在这里 —— 根目录由脚本自身位置推出来，
# 所以整个文件夹挪到哪都能跑。

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=/dev/null
[ -f "$ROOT/scripts/config.sh" ] && . "$ROOT/scripts/config.sh"

FOTO_PORT="${FOTO_PORT:-8765}"
FOTO_BACKLIGHT="${FOTO_BACKLIGHT:-/sys/class/backlight/11-0045/brightness}"
FOTO_BRIGHTNESS_DAY="${FOTO_BRIGHTNESS_DAY:-100}"
FOTO_BRIGHTNESS_NIGHT="${FOTO_BRIGHTNESS_NIGHT:-35}"
FOTO_SCREEN_W="${FOTO_SCREEN_W:-800}"
FOTO_SCREEN_H="${FOTO_SCREEN_H:-480}"
FOTO_LAT="${FOTO_LAT:-51.5074}"
FOTO_LON="${FOTO_LON:--0.1278}"

# 写背光。节点不存在（比如换了屏、或者没权限）就只提示，不中断流程。
set_brightness() {
    local v="$1"
    if [ -w "$FOTO_BACKLIGHT" ]; then
        echo "$v" > "$FOTO_BACKLIGHT" 2>/dev/null \
            || sudo -n sh -c "echo $v > '$FOTO_BACKLIGHT'" 2>/dev/null \
            || echo "family-frame: 无法写 $FOTO_BACKLIGHT（需要权限），亮度未改变"
    else
        echo "family-frame: 背光节点 $FOTO_BACKLIGHT 不可写，跳过亮度设置"
    fi
}

to_min() { echo $((10#${1%%:*} * 60 + 10#${1##*:})); }
