# рендеры -> assets/img/dom/{chisto,zasor}-{ширина}.webp: вечернее небо и размытый город за домом
import sys, random, pathlib
from PIL import Image, ImageDraw, ImageFilter
SRC, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); pre = sys.argv[3] if len(sys.argv) > 3 else "final_"
a = Image.open(SRC / f"{pre}clean.png").convert("RGBA"); b = Image.open(SRC / f"{pre}dirty.png").convert("RGBA"); W, H = a.size; k = W / 960
def mix(c, d, t): return tuple(round(x + (y - x) * t) for x, y in zip(c, d))
sky = Image.new("RGB", (W, H)); d = ImageDraw.Draw(sky)
stops = [(0, (9, 46, 40)), (150, (12, 62, 54)), (290, (38, 108, 94)), (372, (150, 168, 122)), (450, (226, 184, 110)), (690, (60, 50, 40))]
for y in range(H):
    v = y / k
    for (p, c), (q, e) in zip(stops, stops[1:]):
        if p <= v <= q: d.line([(0, y), (W, y)], fill=mix(c, e, (v - p) / (q - p))); break
rnd = random.Random(11)
for layer, (base, col, bl) in enumerate((((300, 345), (62, 118, 104), 4.5), ((330, 365), (24, 76, 66), 2.6))):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(L); x = -20
    while x < 980:
        w = rnd.uniform(26, 58); t = rnd.uniform(*base); g.rectangle([x * k, t * k, (x + w) * k, 460 * k], fill=col + (255,))
        for wy in range(int(t) + 7, 380, 9):
            for wx in range(int(x) + 5, int(x + w) - 5, 8):
                if rnd.random() < .3: g.rectangle([wx * k, wy * k, (wx + 3.4) * k, (wy + 4) * k], fill=(255, 214, 138, 235 if layer else 130))
        x += w + rnd.uniform(3, 30)
    L = L.filter(ImageFilter.GaussianBlur(bl * k)); sky.paste(L, (0, 0), L)
for im, name in ((a, "chisto"), (b, "zasor")):
    o = sky.convert("RGBA"); o.alpha_composite(im); o = o.convert("RGB")
    for w in (700, 1100, 1500, 1920):
        if w <= W: o.resize((w, round(w * 690 / 960)), Image.LANCZOS).save(OUT / f"{name}-{w}.webp", "WEBP", quality=80 if w < 1900 else 76, method=6)
c = SRC / f"{pre}stoyak.png"   # только верхний этаж: область 418x300 от точки 74,94
if c.exists():
    o = sky.crop((148, 188, 984, 788)).convert("RGBA"); o.alpha_composite(Image.open(c).convert("RGBA")); o = o.convert("RGB")
    for w in (440, 836): o.resize((w, round(w * 300 / 418)), Image.LANCZOS).save(OUT / f"stoyak-{w}.webp", "WEBP", quality=80, method=6)
