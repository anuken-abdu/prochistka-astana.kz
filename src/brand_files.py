# Логотип и иконка: images/logo/{logo,ikonka}.png -> шапка (белая труба на зелёном), значки сайта и приложения
import pathlib
import numpy as np
from PIL import Image, ImageFilter
R = pathlib.Path(__file__).resolve().parent.parent; A = R / "assets"
a = np.array(Image.open(R / "images/logo/logo.png").convert("RGBA")).astype(float)
rgb, al = a[..., :3], a[..., 3]
yellow = (rgb[..., 0] - rgb[..., 2]) > 90
out = np.zeros_like(a); out[..., :3] = 255; out[yellow, :3] = (255, 208, 41)
soft = np.clip((al - 150) / 80, 0, 1) * 255            # срезаем светлый ореол вокруг букв
out[..., 3] = soft
im = Image.fromarray(out.astype("uint8")); im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()); print("logo", im.size)
for h, n in ((180, "logo.webp"),): im.resize((round(im.width * h / im.height), h), Image.LANCZOS).save(A / "img" / n, "WEBP", quality=92, method=6)
im.save(R / "images/logo/logo-svetlyy.png")
ic = Image.open(R / "images/logo/ikonka.png").convert("RGBA"); ic = ic.crop(ic.getbbox()); s = max(ic.size); sq = Image.new("RGBA", (s, s)); sq.alpha_composite(ic, ((s - ic.width) // 2, (s - ic.height) // 2))
for px, n in ((192, "icon-192.png"), (512, "icon-512.png"), (32, "favicon-32.png")): sq.resize((px, px), Image.LANCZOS).save(A / n)
sq.resize((256, 256), Image.LANCZOS).save(A / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
# для Android и iPhone система сама скругляет углы: без жёлтой рамки, фон до краёв
g = np.array(sq.convert("RGB")).astype(float); k = s / 1254
row = np.median(g[:, int(70 * k):int(120 * k)], axis=1); lo, hi = int(330 * k), int(930 * k); row[:lo] = row[lo]; row[hi:] = row[hi]   # фон: цвет строк у левого края, без рамки
from PIL import ImageDraw
def full(zoom, px, n):
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).rounded_rectangle([90 * k, 90 * k, s - 90 * k, s - 90 * k], 300 * k, fill=255); m = m.filter(ImageFilter.GaussianBlur(26 * k))
    W = int(s / zoom); o = (W - s) // 2; rows = row[np.clip(np.arange(W) - o, 0, s - 1)]; bg = Image.fromarray(np.repeat(rows[:, None], W, 1).astype("uint8"))
    bg = bg.filter(ImageFilter.GaussianBlur(20)); bg.paste(sq.convert("RGB"), (o, o), m); bg.resize((px, px), Image.LANCZOS).save(A / n)
full(.86, 512, "icon-maskable-512.png"); full(1.06, 180, "apple-touch-icon.png")
