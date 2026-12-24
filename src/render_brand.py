# Картинки для соцсетей (1200x630) по src/og_list.json -> assets/img/og/<key>.jpg. Запуск: python3 src/render_brand.py
import asyncio, base64, hashlib, json, pathlib
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/og"; OUT.mkdir(parents=True, exist_ok=True)
F = ROOT / "assets/fonts"
def ff(n): return base64.b64encode((F / n).read_bytes()).decode()
ICON = ROOT / "assets/icon-512.png"
CSS = f"""
@font-face{{font-family:U;src:url(data:font/woff2;base64,{ff('unbounded-cyrillic-700-normal.woff2')})}}
@font-face{{font-family:O;src:url(data:font/woff2;base64,{ff('onest-cyrillic-600-normal.woff2')})}}
@font-face{{font-family:O;src:url(data:font/woff2;base64,{ff('onest-latin-600-normal.woff2')});unicode-range:U+0000-00FF}}
@font-face{{font-family:U;src:url(data:font/woff2;base64,{ff('unbounded-latin-600-normal.woff2')});unicode-range:U+0000-00FF}}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;background:#f3f1ea;font-family:O;color:#13202b;position:relative;overflow:hidden}}
.g{{position:absolute;inset:0;background-image:linear-gradient(rgba(35,72,245,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(35,72,245,.07) 1px,transparent 1px);background-size:40px 40px}}
.p{{position:absolute;left:0;right:0;top:470px;height:46px;background:#2348f5}}
.f{{position:absolute;top:452px;width:26px;height:82px;background:#ff6b1a;border-radius:4px}}
.b{{position:absolute;left:72px;top:64px;display:flex;align-items:center;gap:18px;font-family:U;font-size:30px}}
.b img{{width:64px;height:64px;border-radius:16px}}
.b small{{display:block;font-family:O;font-size:20px;letter-spacing:.2em;color:#2348f5;margin-top:4px}}
h1{{position:absolute;left:72px;right:72px;top:170px;font-family:U;font-size:{{fs}}px;line-height:1.08;letter-spacing:-.02em}}
.t{{position:absolute;left:72px;bottom:44px;font-size:32px;font-weight:600}}
.t b{{color:#ff6b1a}}
"""
def html(title, icon):
    fs = 66 if len(title) <= 34 else 56 if len(title) <= 52 else 48
    return f"""<html><head><style>{CSS.replace('{fs}', str(fs))}</style></head><body><div class="g"></div><div class="p"></div><div class="f" style="left:860px"></div><div class="f" style="left:300px"></div>
<div class="b"><img src="data:image/png;base64,{icon}"><div>Прочистка<small>АСТАНА</small></div></div><h1>{title}</h1><div class="t">8 708 682 58 77 <b>WhatsApp</b></div></body></html>"""
async def main():
    og = json.loads((ROOT / "src/og_list.json").read_text("utf-8"))
    icon = base64.b64encode(ICON.read_bytes()).decode()
    cache_f = OUT / ".cache.json"; cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    ih = hashlib.md5(ICON.read_bytes() + CSS.encode()).hexdigest()
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1200, "height": 630})
        n = 0
        for url, (key, title) in og.items():
            h = hashlib.md5((ih + title).encode()).hexdigest()
            if cache.get(key) == h and (OUT / f"{key}.jpg").exists(): continue
            await pg.set_content(html(title, icon)); await pg.wait_for_timeout(80)
            await pg.screenshot(path=str(OUT / f"{key}.jpg"), type="jpeg", quality=86); cache[key] = h; n += 1
        await b.close()
    cache_f.write_text(json.dumps(cache)); print("og rendered:", n)
asyncio.run(main())
