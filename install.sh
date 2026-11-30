#!/usr/bin/env bash
# 一次性安装：建目录、给脚本加执行位、打印（或安装）crontab 行。
#
#   ./install.sh            只检查 + 打印要粘的东西
#   ./install.sh --cron     直接把四行写进当前用户的 crontab
#
# 不装任何软件、不联网、不动系统文件。
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
# shellcheck source=/dev/null
[ -f scripts/config.sh ] && . scripts/config.sh

echo "FOTO 装在: $HERE"
echo

mkdir -p photos/cards videos status logs
chmod +x scripts/*.sh scripts/*.py install.sh 2>/dev/null || true

echo "[检查依赖]"
for bin in python3 chromium; do
    if command -v "$bin" >/dev/null 2>&1; then
        echo "  ok   $bin: $(command -v "$bin")"
    else
        echo "  缺   $bin"
    fi
done
if [ -x /usr/lib/chromium/chromium ]; then
    echo "  ok   /usr/lib/chromium/chromium"
else
    echo "  注意 没有 /usr/lib/chromium/chromium，请改 scripts/start-kiosk.sh 里的浏览器路径"
fi
if [ -d /sys/class/backlight ]; then
    echo "  背光节点: $(ls /sys/class/backlight/ | tr '\n' ' ')"
fi
echo

CRON_REFRESH="* * * * * $HERE/scripts/refresh.sh > $HERE/logs/cron-refresh.log 2>&1"
CRON_NIGHT="0 ${FOTO_NIGHT_HOUR:-21} * * * $HERE/scripts/mode.sh night > $HERE/logs/cron-mode.log 2>&1"
CRON_MORNING="0 6 * * * $HERE/scripts/mode.sh photo >> $HERE/logs/cron-mode.log 2>&1"

echo "[开机启动] 把这一行加到 ~/.config/labwc/autostart（或你的桌面会话 autostart）:"
echo "  $HERE/scripts/start-kiosk.sh &"
echo
echo "[定时任务] 三行，crontab -e 粘进去:"
echo "$CRON_REFRESH"
echo "$CRON_NIGHT"
echo "$CRON_MORNING"
echo

if [ "${1:-}" = "--cron" ]; then
    if crontab -l 2>/dev/null | grep -Eq "family-frame|foto-frame"; then
        echo "crontab 里已经有 FOTO 的条目，跳过（避免重复）。"
    else
        ( crontab -l 2>/dev/null; \
          echo "# ── FOTO ──"; \
          echo "$CRON_REFRESH"; echo "$CRON_NIGHT"; echo "$CRON_MORNING" ) | crontab -
        echo "已写入 crontab。"
    fi
fi

echo "下一步：复制 scripts/config.local.example.sh 为 scripts/config.local.sh，按需设置天气坐标，然后把照片丢进 photos/。"
