#!/usr/bin/env python3
"""Generate the demo images shipped in demo/photos/.

These are drawn procedurally (no photographs, no third-party assets), so the
repo carries nothing that belongs to anyone. They exist only so that the page
has something to show on GitHub Pages / on a fresh clone.

Run:  python tools/make-demo-images.py
"""
from pathlib import Path
import math
import random

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "demo" / "photos"
OUT.mkdir(parents=True, exist_ok=True)


def vertical_gradient(size, stops):
    """stops = [(pos 0..1, (r,g,b)), ...] -> smooth vertical gradient image."""
    w, h = size
    strip = Image.new("RGB", (1, 256))
    px = strip.load()
    for y in range(256):
        t = y / 255.0
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                f = (t - p0) / max(1e-6, p1 - p0)
                px[0, y] = tuple(int(c0[k] + (c1[k] - c0[k]) * f) for k in range(3))
                break
        else:
            px[0, y] = stops[-1][1]
    return strip.resize((w, h), Image.BICUBIC)


def add_grain(img, sigma=6, amount=0.06):
    noise = Image.effect_noise(img.size, sigma).convert("L")
    noise = noise.filter(ImageFilter.GaussianBlur(0.6))
    return Image.blend(img, Image.merge("RGB", (noise, noise, noise)), amount)


def add_vignette(img, strength=0.55):
    w, h = img.size
    mask = Image.radial_gradient("L").resize((w, h), Image.BICUBIC)  # dark at edges
    mask = mask.point(lambda v: int(v * strength))
    black = Image.new("RGB", (w, h), (0, 0, 0))
    return Image.composite(black, img, mask)


def ridge_layer(size, baseline, amplitude, color, seed, blur=2.2):
    """One soft mountain silhouette."""
    w, h = size
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rnd = random.Random(seed)
    pts = []
    n = 7
    phase = [rnd.uniform(0, math.tau) for _ in range(2)]
    for i in range(w + 1):
        x = i / w
        y = baseline + amplitude * (
            0.55 * math.sin(x * n + phase[0]) + 0.45 * math.sin(x * (n * 2.3) + phase[1])
        )
        pts.append((i, y))
    d.polygon(pts + [(w, h), (0, h)], fill=color)
    return layer.filter(ImageFilter.GaussianBlur(blur))


def scene_dawn_ridge():
    size = (960, 1280)  # portrait: shows the black side bars honestly
    base = vertical_gradient(size, [
        (0.00, (18, 24, 42)), (0.32, (58, 62, 96)),
        (0.55, (196, 128, 96)), (0.70, (232, 176, 118)),
        (0.80, (246, 208, 150)), (1.00, (250, 226, 178)),
    ])
    img = base.convert("RGBA")

    sun = Image.new("RGBA", size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sun)
    cx, cy, r = size[0] * 0.62, size[1] * 0.72, 70
    for i in range(28, 0, -1):
        rr = r + i * 9
        a = int(3 + 30 * (1 - i / 28))
        ds.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 226, 170, a))
    ds.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 240, 205, 235))
    img = Image.alpha_composite(img, sun.filter(ImageFilter.GaussianBlur(9)))

    for i, (base_y, amp, col) in enumerate([
        (0.78, 26, (96, 84, 100, 210)),
        (0.84, 20, (62, 56, 76, 230)),
        (0.90, 14, (38, 36, 52, 245)),
        (0.96, 8, (20, 20, 30, 255)),
    ]):
        img = Image.alpha_composite(
            img, ridge_layer(size, size[1] * base_y, amp, col, seed=11 + i)
        )

    out = img.convert("RGB")
    out = add_grain(out, 5, 0.05)
    return add_vignette(out, 0.35)


def scene_dusk_water():
    size = (1280, 800)
    base = vertical_gradient(size, [
        (0.00, (24, 30, 54)), (0.30, (74, 62, 92)),
        (0.48, (206, 126, 96)), (0.52, (232, 168, 118)),
        (0.53, (34, 44, 62)), (1.00, (12, 18, 28)),
    ])
    img = base.convert("RGBA")

    sun = Image.new("RGBA", size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sun)
    cx, cy = size[0] * 0.30, size[1] * 0.515
    ds.ellipse([cx - 44, cy - 44, cx + 44, cy + 44], fill=(255, 234, 190, 230))
    img = Image.alpha_composite(img, sun.filter(ImageFilter.GaussianBlur(11)))

    refl = Image.new("RGBA", size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(refl)
    rnd = random.Random(3)
    for _ in range(120):
        y = rnd.uniform(0.53, 1.0) * size[1]
        spread = 30 + (y / size[1] - 0.53) * 520
        x = cx + rnd.uniform(-spread, spread)
        ln = rnd.uniform(6, 40)
        a = int(120 * (1 - (y / size[1] - 0.53) / 0.47))
        dr.line([(x - ln / 2, y), (x + ln / 2, y)], fill=(255, 214, 160, max(8, a)), width=2)
    img = Image.alpha_composite(img, refl.filter(ImageFilter.GaussianBlur(1.6)))

    out = img.convert("RGB")
    out = add_grain(out, 4, 0.04)
    return add_vignette(out, 0.45)


def scene_bokeh():
    size = (1280, 800)
    base = vertical_gradient(size, [
        (0.00, (8, 12, 26)), (0.55, (16, 24, 46)), (1.00, (6, 9, 18)),
    ])
    img = base.convert("RGBA")

    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rnd = random.Random(7)
    palette = [(255, 198, 120), (150, 200, 255), (255, 160, 120), (190, 255, 220)]
    for _ in range(46):
        r = rnd.uniform(14, 74)
        x, y = rnd.uniform(0, size[0]), rnd.uniform(0, size[1])
        col = rnd.choice(palette)
        a = int(rnd.uniform(10, 46))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
    img = Image.alpha_composite(img, layer.filter(ImageFilter.GaussianBlur(7)))

    sharp = Image.new("RGBA", size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sharp)
    for _ in range(10):
        r = rnd.uniform(3, 7)
        x, y = rnd.uniform(0, size[0]), rnd.uniform(0, size[1])
        ds.ellipse([x - r, y - r, x + r, y + r], fill=(255, 236, 200, 210))
    img = Image.alpha_composite(img, sharp.filter(ImageFilter.GaussianBlur(0.8)))

    out = img.convert("RGB")
    out = add_grain(out, 6, 0.07)
    return add_vignette(out, 0.55)


def scene_dunes():
    size = (1280, 800)
    base = vertical_gradient(size, [
        (0.00, (232, 206, 168)), (0.45, (222, 186, 142)),
        (0.70, (206, 164, 118)), (1.00, (176, 132, 92)),
    ])
    img = base.convert("RGBA")

    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rnd = random.Random(19)
    for i in range(5):
        base_y = size[1] * (0.42 + i * 0.13)
        pts = []
        n = 3 + i
        phase = rnd.uniform(0, math.tau)
        for x in range(size[0] + 1):
            t = x / size[0]
            y = base_y + 34 * math.sin(t * n * math.pi + phase) + 14 * math.sin(t * 9)
            pts.append((x, y))
        shade = (196 - i * 16, 150 - i * 14, 104 - i * 12, 255)
        d.polygon(pts + [(size[0], size[1]), (0, size[1])], fill=shade)
    img = Image.alpha_composite(img, layer.filter(ImageFilter.GaussianBlur(3.5)))

    out = img.convert("RGB")
    out = add_grain(out, 7, 0.06)
    return add_vignette(out, 0.4)


def scene_rain_glass():
    """Wet window at night: warm street glow behind vertical droplet trails."""
    size = (1280, 800)
    base = vertical_gradient(size, [
        (0.00, (10, 12, 20)), (0.40, (26, 24, 30)),
        (0.72, (54, 40, 32)), (1.00, (18, 15, 16)),
    ])
    img = base.convert("RGBA")

    glow = Image.new("RGBA", size, (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    for cx, cy, r, col in [
        (size[0] * 0.34, size[1] * 0.86, 210, (255, 176, 96, 70)),
        (size[0] * 0.72, size[1] * 0.92, 250, (255, 208, 140, 46)),
        (size[0] * 0.55, size[1] * 0.30, 300, (86, 96, 150, 26)),
    ]:
        dg.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(90)))

    trails = Image.new("RGBA", size, (0, 0, 0, 0))
    dt = ImageDraw.Draw(trails)
    rnd = random.Random(23)

    for _ in range(70):
        x = rnd.uniform(0, size[0])
        y0 = rnd.uniform(-40, size[1] * 0.9)
        ln = rnd.uniform(60, 420)
        a = int(rnd.uniform(10, 34))
        w = 1 if rnd.random() < 0.7 else 2
        dt.line([(x, y0), (x + rnd.uniform(-3, 3), y0 + ln)],
                fill=(220, 226, 240, a), width=w)

    for _ in range(90):
        r = rnd.uniform(1.6, 5.2)
        x, y = rnd.uniform(0, size[0]), rnd.uniform(0, size[1])
        dt.ellipse([x - r, y - r, x + r, y + r], fill=(255, 246, 226, int(rnd.uniform(26, 70))))

    img = Image.alpha_composite(img, trails.filter(ImageFilter.GaussianBlur(0.9)))

    sparkle = Image.new("RGBA", size, (0, 0, 0, 0))
    dsp = ImageDraw.Draw(sparkle)
    for _ in range(26):
        r = rnd.uniform(1.0, 2.4)
        x, y = rnd.uniform(0, size[0]), rnd.uniform(0, size[1])
        dsp.ellipse([x - r, y - r, x + r, y + r], fill=(255, 252, 240, 190))
    img = Image.alpha_composite(img, sparkle)

    out = img.convert("RGB")
    out = add_grain(out, 6, 0.05)
    return add_vignette(out, 0.6)


if __name__ == "__main__":
    jobs = [
        ("01-dawn-ridge.jpg", scene_dawn_ridge, 88),
        ("02-dusk-water.jpg", scene_dusk_water, 90),
        ("03-bokeh-night.jpg", scene_bokeh, 86),
        ("04-rain-glass.jpg", scene_rain_glass, 88),
    ]
    for name, fn, q in jobs:
        im = fn()
        im.save(OUT / name, "JPEG", quality=q, optimize=True)
        print(name, im.size)
