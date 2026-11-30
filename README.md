# FOTO

**A quiet, private photo display.**

挂在树莓派上的一块小屏：**滚动相册 + 时间 + 天气 + 农历**。白天放照片，夜里只剩一个大时钟。

全套就是一个静态页面 + 几个脚本，没有框架、没有数据库、不用登录、不连云端。照片丢进一个文件夹就自动参与滚动，生日那天可以挂卡片。断网时照片照放，只是天气不更新。

已经在家里常驻跑了大约一年，是进出门时会被顺手看一眼的那个东西。

![白天：相册 + 侧栏](docs/screenshots/day.png)

<table>
<tr>
<td width="50%"><img src="docs/screenshots/portrait.png" alt="竖构图照片留黑边"></td>
<td width="50%"><img src="docs/screenshots/night.png" alt="夜间模式：只剩时间"></td>
</tr>
<tr>
<td>竖构图不裁脸，左右留黑边</td>
<td>夜里 21:00 起只剩时间、天气、农历</td>
</tr>
</table>

> 截图里的照片是程序画出来的示例图（`tools/make-demo-images.py`），不是任何人拍的照片。仓库里不含真实照片。

**在线演示**：<https://e16a.github.io/family-frame/> — 打开就是上面这个界面，照片、天气都是假数据。
加 `?mode=night` 可以立刻看夜间版。

---

## 它是怎么想的

- **常驻位置的东西要安静。** 没有人点它、没有人登录它。它会自己换照片，自己到点变暗。
- **相册要好加。** 不用导入、不用打标签、不用管顺序。把图丢进 `photos/`，一分钟内出现在屏上。
- **夜里不要亮。** 21:00 之后照片消失，只剩一个足够在黑暗里看清的大时间，亮度降到 35。半夜起来看时间，是这台机器一年里最实在的用途。
- **不要依赖任何服务。** 唯一的对外请求是按小时抓一次天气，失败了就显示上一次的值。

## 硬件与系统（实测环境）

| 项 | 值 |
|---|---|
| 主板 | Raspberry Pi 5 8GB |
| 系统 | Debian 13 (trixie), aarch64, Wayland / labwc |
| 屏幕 | 5 寸 DSI MIPI，800×480 @60Hz（`wlr-randr`: `DSI-2`, 154×86mm） |
| 浏览器 | Chromium 147，kiosk 全屏 |
| 背光 | `/sys/class/backlight/11-0045/brightness` |
| 常驻进程 | 只有 `python3 -m http.server` 和 Chromium |

不是必须这套：任何能跑全屏 Chromium 的板子都行，尺寸改成你自己的即可（见下面「换屏幕」）。

## 工作方式

没有常驻后端，状态就是几个 JSON 文件。页面每 60 秒重读一次清单。

```
photos/  ──┐
           ├── make-manifest.py ──► status/manifest.json ──┐
videos/  ──┘                                                │
                                                            ├── index.html
open-meteo ──► update-weather.py ──► status/weather.json ──┤   (Chromium kiosk
                                                            │    全屏，只连 127.0.0.1)
mode.sh ──────────────────────────► status/display.json ───┘
```

crontab 三行：

```cron
* * * * *  $ROOT/scripts/refresh.sh       # 重建清单 + 按小时抓天气 + 维持日/夜模式
0 21 * * * $ROOT/scripts/mode.sh night    # 入夜
0 6  * * * $ROOT/scripts/mode.sh photo    # 早上切回相册
```

`refresh.sh` 每分钟跑一次，本身很轻（启动一个 python 扫目录、写一个 JSON、读一个时间戳），在 Pi 5 上单次开销可以忽略。

如果 `status/manifest.json` 还不存在（刚 clone、脚本没跑过），页面会退回读 `demo/manifest.json`——所以第一次打开看到的是示例图，不是空白。真正的清单出来后它就不再出现。

## 安装

```bash
git clone https://github.com/e16a/family-frame.git ~/family-frame
cd ~/family-frame
./install.sh          # 建目录、加执行位、检查依赖、打印要粘的行
```

然后：

1. 复制本地配置模板并修改天气坐标（默认是伦敦示例值）：

   ```bash
   cp scripts/config.local.example.sh scripts/config.local.sh
   ```

   `scripts/config.local.sh` 已加入 `.gitignore`，你的坐标不会进入 Git。
2. 把照片丢进 `photos/`。
3. `crontab -e`，粘入 `install.sh` 打印的三行（或者 `./install.sh --cron` 让它自己写）。
4. 在 `~/.config/labwc/autostart` 加一行开机拉起：

   ```sh
   ~/family-frame/scripts/start-kiosk.sh &
   ```

5. `./scripts/start-kiosk.sh` 手动跑一次看效果。

整个文件夹放哪都行：脚本里的路径都是从脚本自身位置推出来的，没有写死的绝对路径。

## 配置

公共默认值在 `scripts/config.sh`；每台机器的个人设置放在 `scripts/config.local.sh`（由上面的模板复制）。修改后下次 cron 或启动时生效，不用重启。

| 变量 | 默认 | 说明 |
|---|---|---|
| `FOTO_LAT` / `FOTO_LON` | `51.5074` / `-0.1278` | 天气坐标；在 `config.local.sh` 设置，发送前自动四舍五入到 `0.1°` |
| `FOTO_NIGHT_HOUR` | `21` | 几点入夜 |
| `FOTO_BRIGHTNESS_DAY` | `100` | 白天亮度 |
| `FOTO_BRIGHTNESS_NIGHT` | `35` | 夜间亮度 |
| `FOTO_BACKLIGHT` | `/sys/class/backlight/11-0045/brightness` | 背光节点，`ls /sys/class/backlight/` 看你的名字 |
| `FOTO_SCREEN_W` / `FOTO_SCREEN_H` | `800` / `480` | Chromium 窗口尺寸 |
| `FOTO_PORT` | `8765` | 本地端口，只听 `127.0.0.1` |

### 换屏幕

改两处：

1. `scripts/config.local.sh` 里的 `FOTO_SCREEN_W/H`；
2. `index.html` 顶部 `:root` 里的 `--side-w`（侧栏宽度）、`--time-size`、`--night-time-size`。

侧栏是固定宽度的，相册区吃掉剩下的空间。屏幕越宽，侧栏和字号都要跟着加大，否则字会小得像贴在角上。

### 节奏

`index.html` 顶部三个常数：

```js
const PHOTO_SECONDS = 18;   // 每张停留
const VIDEO_SECONDS = 90;   // 视频兜底上限
```

18 秒 × 170 张 ≈ 一轮 51 分钟。也就是说同一张照片一天会遇到十几次，但不会有"怎么又是这张"的压迫感。想更慢就调大。

## 加照片

直接把文件拷进 `photos/`，可以再分文件夹（`photos/2019/`、`photos/给孩子的/`…）。支持 `jpg / jpeg / png / webp / gif`。

- 新照片**一分钟内**出现在屏上，不用重启任何东西。
- 每次重建清单都会**重新打乱**顺序，所以不会出现固定的播放序列。
- 竖构图不裁剪，`object-fit: contain`，左右留黑边 —— 宁可浪费像素，也不要把人脸裁掉一半。
- 视频丢进 `videos/`（只扫第一层），支持 `mp4 / webm / m4v`。MOV 请先转码，Chromium 认不了。

## 生日卡与日程插播

`photos/cards/` 里的图片不进日常轮播。只有 `photos/cards/schedule.txt` 里命中「当天日期 + 时间窗」的卡片才会被插进去：

```
2026-05-20|08:00|22:00|birthday.jpg
```

写一行就够，日期一过自动失效，不用回来清理。

**为什么不是直接丢进 `photos/`**：算一下就明白。170 张照片、每张 18 秒，一轮 51 分钟；一张卡混在里面只占 0.6% 的屏幕时间——从早看到晚，很可能一次都没撞上。所以卡片是按固定间隔插的：

```bash
FOTO_CARD_EVERY=4   # 每 4 张照片插一张卡（默认，平均每 72 秒露一次）
FOTO_CARD_EVERY=1   # 一张照片一张卡交替 —— 生日当天用这个
```

浏览器还会打乱顺序，实际间隔忽密忽疏，最长空档约为平均值的几倍。重要日子建议直接用 `1`。

## 夜间模式

- 21:00 切：照片消失，只剩时间、日期、天气、农历，亮度 35。
- 06:00 切回相册。
- 页面里 `?mode=night` / `?mode=photo` 可以立刻预览，不用等时间。
- 命令行：`scripts/mode.sh photo|night|auto`。

某天想推迟入夜（要一起看照片、或者卡片窗口还没跑完），在 `night-mode-oneoff.txt` 写一行：

```
2026-10-16|22:00
```

那天 21:00 的切换会被拒绝，改由 `auto` 到点再切；日期一过自动失效。不用改 crontab，也不用记得改回来。

## 踩过的坑

这一年真正花时间的都不是功能，是这些：

**1. 玻璃模糊背景 = 全屏发灰。**
最早想给竖构图的照片垫一层模糊副本当背景（`filter: blur()` + `transform`）。结果在这台机器上（Pi 5 的 V3D 图形栈走 ANGLE）这两个属性会强制生成额外的合成面，而合成器把它们**错误地以约 41% 的不透明度叠在**照片上：屏幕上的对比度只剩四成，所有照片看着像蒙了一层灰，怎么调 CSS 都没用。逐像素测过三张不同照片，去掉后恢复到 98.3%~99.6%。结论：照片只 `contain`、背景纯黑、分层用预模糊的图或纯色。代价是竖图两侧变成纯黑边——可以接受。

**2. 背光节点不叫 `backlight`。**
MIPI 面板在这套系统里报成 `11-0045`。换面板名字会变，所以它被放进配置，找不到节点时只提示、不中断。

**3. 天气别每分钟拉。**
一开始 `refresh` 每分钟请求一次 open-meteo，纯属浪费。改成：有 `weather.json` 的时间戳就每小时一次；上次失败则 5 分钟重试，免得"天气更新失败"在屏上挂整整一小时。

**4. 日志会无限长。**
`refresh.sh` 每分钟写一段日志，不轮转的话几个月就是几十 MB（实测一年能到几十 MB、几十万行）。所以脚本里 5MB 自动轮转，只留一代。

**5. 农历字符串各平台不一致。**
`Intl.DateTimeFormat('zh-CN-u-ca-chinese')` 在不同 Chromium/ICU 版本上会给出"十一月廿二"、"11月22"、"冬月廿二"等不同写法。所以月份和日期要拆开分别归一，认不出来就原样显示，不能假设格式固定。

**6. 卡片不能只是"扔进池子"。**
见上一节的百分比计算。日程逻辑写对了，可见度错了，等于没做。

**7. `contain` + 常用照片比例必然有黑边。**
4:3 和 3:2 的照片在 580×480 的区域里都填不满。用 `cover` 会裁掉脑袋和风景。选了黑边，并且不再用"模糊填充"去补（第 1 条）。

**8. 状态用文件，省掉一整个后端。**
不需要 socket、不需要 API、不需要鉴权：`status/*.json` 就是接口。调试时 `cat` 一下就知道屏上为什么是那个样子。

## 目录

```
family-frame/
├── index.html                  整个界面：相册、时钟、天气、农历、夜间屏（单文件）
├── install.sh                  建目录 / 检查依赖 / 打印 crontab 行
├── scripts/
│   ├── config.sh               公共默认值 + 加载本地配置
│   ├── config.local.example.sh 本地配置模板（复制后使用）
│   ├── config.local.sh         个人配置（本地创建，Git 忽略）
│   ├── _lib.sh                 公共部分：定位根目录、读配置、写亮度
│   ├── refresh.sh              每分钟：重建清单 + 天气节流 + 维护日/夜模式
│   ├── mode.sh                 photo | night | auto
│   ├── make-manifest.py        扫 photos/ 和 videos/ → status/manifest.json
│   ├── update-weather.py       open-meteo → status/weather.json
│   └── start-kiosk.sh          http.server + Chromium kiosk
├── photos/                     你的照片（不提交）
│   └── cards/                  按日程插播的卡片 + schedule.txt
├── videos/                     你的视频（不提交）
├── status/                     运行期状态 JSON（不提交）
├── logs/                       日志（不提交，5MB 自动轮转）
├── demo/                       演示数据：程序生成的图 + 假清单
├── tools/make-demo-images.py   画那几张演示图
└── docs/screenshots/           README 用的截图
```

## 隐私

- 仓库里没有任何真实照片、视频、日志或个人坐标。演示图是 `tools/make-demo-images.py` 现画的。
- 运行时唯一的对外请求是 `api.open-meteo.com`，由本机脚本发起；坐标发送前自动四舍五入到小数点后一位（约 10 公里级别，具体距离随纬度变化），原始坐标只保存在被 Git 忽略的本地配置中。
- 页面自己只连 `127.0.0.1`，静态服务器也只监听回环地址，局域网里别的机器直接访问不到。
- `.gitignore` 排除 `photos/`、`videos/`、`status/`、`logs/` 和 `scripts/config.local.sh`，防止顺手 `git add .` 时把照片、运行状态或个人坐标推上去。

---

## English

FOTO is a quiet, private display for a home: a shuffled photo slideshow, a clock, local weather and the Chinese lunar date, with a night mode that drops everything except a large clock. It is a single static page driven by a handful of JSON files that a cron job rewrites every minute — no framework, no database, no account, no cloud. Drop images into `photos/` and they join the rotation within a minute; schedule one-off cards (birthdays, anniversaries) with a plain-text timetable. The only outbound request is an hourly weather lookup; coordinates are rounded to one decimal place before leaving the device, and per-device configuration stays out of Git. Runs about a year unattended on a Pi 5 with a 5-inch 800×480 DSI panel. MIT licensed.

## License

MIT.
