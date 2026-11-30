# FOTO 配置
#
# 被 scripts/_lib.sh 引用（`foto-mode`、`foto-refresh`、`start-kiosk.sh` 都读这里）。
# 改完保存即可，下一次 cron 或下一次启动就生效，不用重启任何东西。
# 每一项都可以用同名环境变量临时覆盖，例如：
#     FOTO_BRIGHTNESS_NIGHT=20 ./scripts/mode.sh night

# 每台机器的私有配置（例如天气坐标）放在 config.local.sh。
# 该文件已加入 .gitignore；复制 config.local.example.sh 后再编辑。
_CONFIG_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -f "$_CONFIG_DIR/config.local.sh" ]; then
    # shellcheck source=/dev/null
    . "$_CONFIG_DIR/config.local.sh"
fi
unset _CONFIG_DIR

# ── 天气坐标（本地配置优先）────────────────────────────────────────
# 放的是你所在城市的大致经纬度，只写数字，不要带 ° 号。
# 公共默认值是伦敦市中心，仅作示例；不要把精确家庭坐标写入这个跟踪文件。
FOTO_LAT="${FOTO_LAT:-51.5074}"
FOTO_LON="${FOTO_LON:--0.1278}"

# ── 入夜时间 ───────────────────────────────────────────────────────
# 24 小时制的"小时"数，到点切夜间模式（只剩时间、天气、农历，亮度调低）。
# 早晨由 cron 的 `mode.sh photo` 切回相册。
FOTO_NIGHT_HOUR="${FOTO_NIGHT_HOUR:-21}"

# ── 亮度 ───────────────────────────────────────────────────────────
# 数值范围看面板自己报的最大值（cat .../max_brightness）。晚上不要太亮。
FOTO_BRIGHTNESS_DAY="${FOTO_BRIGHTNESS_DAY:-100}"
FOTO_BRIGHTNESS_NIGHT="${FOTO_BRIGHTNESS_NIGHT:-35}"

# ── 背光节点 ───────────────────────────────────────────────────────
# `ls /sys/class/backlight/` 看你这块屏叫什么，换成对应目录名。
# 找不到节点也不会报错，只是调不了亮度。
FOTO_BACKLIGHT="${FOTO_BACKLIGHT:-/sys/class/backlight/11-0045/brightness}"

# ── 屏幕 ───────────────────────────────────────────────────────────
# Chromium 窗口大小，通常就是面板分辨率。改了它，记得把 index.html 顶部
# :root 里的 --side-w / 字号一起调，否则侧栏比例会不对。
FOTO_SCREEN_W="${FOTO_SCREEN_W:-800}"
FOTO_SCREEN_H="${FOTO_SCREEN_H:-480}"

# 本地 HTTP 端口（只听 127.0.0.1，不对外网开放）
FOTO_PORT="${FOTO_PORT:-8765}"
