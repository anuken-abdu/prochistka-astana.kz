# Иконки и картинки для соцсетей (1200x630) по src/og_list.json. Запуск: python3 src/build.py && python3 src/render_brand.py
import asyncio, base64, io, json, pathlib, re
from PIL import Image
from playwright.async_api import async_playwright
import art
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/og"; OUT.mkdir(parents=True, exist_ok=True)
SITE_CSS = re.sub(r"url\(/(assets/fonts/[^)]+)\)", lambda m: "url(data:font/woff2;base64," + base64.b64encode((ROOT / m[1]).read_bytes()).decode() + ")", (ROOT / "assets/styles.css").read_text("utf-8"))
MARK = '<circle cx="24" cy="24" r="19" fill="none" stroke="#fff" stroke-width="7"/><path fill="#ffd029" d="M9.6 28Q16.8 24 24 28T38.4 28A15 15 0 0 1 9.6 28Z"/>'
CSS = """body{width:1200px;height:630px;padding:0;background:var(--g);color:#fff;overflow:hidden;position:relative}
.l{position:absolute;left:60px;top:52px;display:flex;align-items:center;gap:16px;font:800 42px/1 Xc}.l svg{width:58px;height:58px}
h1{position:absolute;left:60px;top:158px;width:600px;z-index:2;font-size:%dpx;line-height:.88}
.t{position:absolute;left:60px;bottom:52px;background:var(--y);color:var(--ink);font:800 62px/1 Xc;padding:14px 24px 16px;border-radius:6px}
.h{position:absolute;right:0;top:0;width:590px;height:630px;overflow:hidden}.h img{position:absolute;left:-34px;top:0;width:878px;max-width:none;height:auto}
.h::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#0b3b33 0,rgba(11,59,51,0) 90px)}
.h .b{clip-path:inset(%s)}"""
DOM = {n: "data:image/webp;base64," + base64.b64encode((ROOT / f"assets/img/dom/{n}-1500.webp").read_bytes()).decode() for n in ("chisto", "zasor")}
STOYAK = "data:image/webp;base64," + base64.b64encode((ROOT / "assets/img/dom/stoyak-836.webp").read_bytes()).decode()
ON = {"uslugi-zasor-unitaza": "zasor-unitaza", "uslugi-zasor-vanny": "zasor-vanny", "uslugi-prochistka-stoyaka": "prochistka-stoyaka", "uslugi-kafe-restorany": "kafe-restorany"}
def clip(a): x, y, w, h = art.AREAS[a]; return f"{y/6.9:.2f}% {100-(x+w)/9.6:.2f}% {100-(y+h)/6.9:.2f}% {x/9.6:.2f}%"
def pic(key):
    if ON.get(key) == "prochistka-stoyaka": return f'<img src="{STOYAK}" style="left:{-34+878*.07708:.0f}px;top:{631*.13623:.0f}px;width:{878*.43542:.0f}px">'
    return f'<img class="b" src="{DOM["zasor"]}">'
def html(key, title):
    fs = 104 if len(title) <= 34 else 88
    if max(len(w) for w in title.split()) > 13: fs = min(fs, 80)
    return f"""<html lang="ru"><head><style>{SITE_CSS}{CSS % (fs, clip(ON.get(key, "zasor-rakoviny")))}</style></head><body><div class="h"><img src="{DOM["chisto"]}">{pic(key)}</div>
<div class="l"><svg viewBox="0 0 48 48">{MARK}</svg>Прочистка Астана</div><h1>{title}</h1><div class="t">8 708 682 58 77</div></body></html>"""
def icon(size, scale, radius):
    k = size * scale / 48; o = (size - 48 * k) / 2
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" style="display:block"><rect width="{size}" height="{size}" rx="{size*radius}" fill="#0b3b33"/><g transform="translate({o} {o}) scale({k})">{MARK}</g></svg>'
async def main():
    og = json.loads((ROOT / "src/og_list.json").read_text("utf-8"))
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1200, "height": 630})
        for url, (key, title) in og.items():
            await pg.set_content(html(key, title)); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(60)
            await pg.screenshot(path=str(OUT / f"{key}.jpg"), type="jpeg", quality=84)
        async def ic(name, size, scale, radius):
            await pg.set_viewport_size({"width": size, "height": size}); await pg.set_content(f'<body style="margin:0;background:transparent">{icon(size, scale, radius)}</body>')
            d = await pg.screenshot(omit_background=True); (ROOT / "assets" / name).write_bytes(d); return d
        await ic("icon-192.png", 192, .74, .2); d = await ic("icon-512.png", 512, .74, .2); await ic("icon-maskable-512.png", 512, .6, 0); await ic("apple-touch-icon.png", 180, .7, 0); await ic("favicon-32.png", 32, .94, .2)
        Image.open(io.BytesIO(d)).save(ROOT / "assets/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
        await b.close()
    print("og:", len(og))
asyncio.run(main())
