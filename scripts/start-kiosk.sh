#!/usr/bin/env bash
# 拉起显示屏：一个本地静态服务器 + 一个全屏 Chromium。
# 一般由 ~/.config/labwc/autostart 在图形会话起来后调用，也可以手动跑。
set -uo pipefail
. "$(dirname "$0")/_lib.sh"

KIOSK_URL="http://127.0.0.1:${FOTO_PORT}/index.html"

# Wayland 会话环境。默认对应 Raspberry Pi OS 的 labwc 会话（DISPLAY=:1）。
# 用 X11 桌面的话删掉 --ozone-platform=wayland 并把 DISPLAY 改成 :0。
export DISPLAY="${DISPLAY:-:1}"
export WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-wayland-0}"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
export XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}"
export XCURSOR_SIZE=24

# 先清掉上一轮
for pid in $(fuser "${FOTO_PORT}/tcp" 2>/dev/null); do
    kill -9 "$pid" 2>/dev/null || true
done
pkill -9 -f "chromium.*127.0.0.1:${FOTO_PORT}" 2>/dev/null || true
sleep 1

# 按时间定亮度（不依赖 status/display.json，冷启动也对）
HOUR=$(date '+%H'); HOUR="${HOUR#0}"
if [ "$HOUR" -ge "${FOTO_NIGHT_HOUR:-21}" ] || [ "$HOUR" -lt 6 ]; then
    set_brightness "$FOTO_BRIGHTNESS_NIGHT" >/dev/null
else
    set_brightness "$FOTO_BRIGHTNESS_DAY" >/dev/null
fi

mkdir -p "$ROOT/logs" "$ROOT/status"

# 静态服务器：只监听本地回环
nohup python3 -m http.server "$FOTO_PORT" --bind 127.0.0.1 --directory "$ROOT" \
    > "$ROOT/logs/http-server.log" 2>&1 &
HTTP_PID=$!
echo "http server: pid $HTTP_PID, port $FOTO_PORT, root $ROOT"

sleep 2

# Chromium kiosk。
# --use-angle=gles + --ozone-platform=wayland 是 Pi 5 上跑通硬件合成的那一套；
# --force-device-scale-factor=1 防止高 DPI 下页面被放大后侧栏错位。
nohup /usr/lib/chromium/chromium \
    --kiosk \
    --start-fullscreen \
    --new-window \
    --window-position=0,0 \
    --window-size="${FOTO_SCREEN_W},${FOTO_SCREEN_H}" \
    --force-device-scale-factor=1 \
    --ozone-platform=wayland \
    --use-angle=gles \
    --enable-gpu-rasterization \
    --js-flags=--no-decommit-pooled-pages \
    --autoplay-policy=no-user-gesture-required \
    --no-default-browser-check \
    --noerrdialogs \
    --disable-infobars \
    --disable-session-crashed-bubble \
    --disable-pings \
    --user-data-dir="$HOME/.cache/family-frame/chromium-profile" \
    --disk-cache-dir="$HOME/.cache/family-frame/chromium-cache" \
    --disk-cache-size=104857600 \
    "$KIOSK_URL" > "$ROOT/logs/chromium.log" 2>&1 &

echo "chromium: pid $!, $KIOSK_URL"
