# Баннеры страниц для ссылок в мессенджерах и соцсетях (1200x630): свой кадр и крупный заголовок у каждой страницы.
# Запуск: python3 src/build.py && python3 src/render_brand.py && python3 src/build.py
import asyncio, base64, functools, http.server, io, json, pathlib, re, threading
from PIL import Image
from playwright.async_api import async_playwright
from data import DISTRICTS, KOSSHY, CITY_IN
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/og"; OUT.mkdir(parents=True, exist_ok=True)
W, H, PW = 1200, 630, 640          # ширина фото справа
b64 = lambda b, t: f"data:{t};base64," + base64.b64encode(b).decode()
FONT = "".join(f'@font-face{{font-family:Xc;font-weight:800;src:url({b64((ROOT / f"assets/fonts/sofia-xc-{s}-800-normal.woff2").read_bytes(), "font/woff2")});unicode-range:{r}}}'
               for s, r in (("cyrillic", "U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116"), ("latin", "U+0000-00FF,U+2000-206F"), ("cyrillic-ext", "U+0460-048F,U+0492-04AF,U+04B2-052F")))
LOGO = b64((ROOT / "assets/img/logo.webp").read_bytes(), "image/webp")
F, D3 = "photos/", "3d/"
# страница: (кадр, область x0,y0,x1,y1 или None — по центру, заголовок)
B = {
    "home": (D3 + "dom", (60, 30, 1110, 1064), f"Прочистка канализации {CITY_IN}"),
    "uslugi": (F + "oborudovanie", (0, 0, 1024, 860), f"Услуги прочистки {CITY_IN}"),
    "uslugi-ustranenie-zasorov": (F + "truba-do", None, "Устранение засоров"),
    "uslugi-prochistka-kanalizacii": (F + "hero", (330, 330, 1034, 1024), "Прочистка канализации"),
    "uslugi-zasor-unitaza": (F + "zasor-unitaz", None, "Засор унитаза"),
    "uslugi-zasor-rakoviny": (F + "zasor-rakovina", None, "Засор раковины и мойки"),
    "uslugi-zasor-vanny": (F + "zasor-vanna", None, "Засор ванны и душа"),
    "uslugi-prochistka-stoyaka": (F + "stoyak", None, "Прочистка стояка и лежака"),
    "uslugi-mehanicheskaya-prochistka": (F + "trosovaya-mashina", None, "Прочистка тросом"),
    "uslugi-gidrodinamicheskaya-promyvka": ("split", None, "Промывка под давлением"),
    "uslugi-videodiagnostika": (F + "videodiagnostika", None, "Осмотр трубы камерой"),
    "uslugi-chastnyy-dom": (F + "chastnyy-dom", None, "Канализация частного дома"),
    "uslugi-livnevka": (D3 + "livnevka", (240, 0, 880, 630), "Ливневая канализация"),
    "uslugi-kafe-restorany": (F + "kafe-zhirouloviteli", None, "Кафе и рестораны"),
    "kak-prochishchaem": (F + "oborudovanie", (0, 660, 1024, 1500), "Как мы прочищаем"),
    "rajony": (F + "avtomobil", (0, 0, 1040, 1024), "Все районы Астаны"),
    "rajony-esil": (F + "hero", (870, 100, 1536, 756), None),
    "rajony-almatinskiy": (F + "avtomobil", (590, 180, 1180, 761), None),
    "rajony-saryarka": (F + "stoyak", (440, 250, 1024, 825), None),
    "rajony-baikonur": (F + "trosovaya-mashina", (230, 260, 1024, 1024), None),
    "rajony-nura": (F + "chastnyy-dom", (430, 160, 1024, 745), None),
    "rajony-kosshy": (D3 + "chastnyy-dom", (430, 0, 1070, 630), None),
    "voprosy": (D3 + "kuhnya", (300, 0, 940, 630), "Вопросы о прочистке"),
    "kontakty": (F + "avtomobil", (420, 60, 1400, 1024), "Вызвать мастера"),
    "politika": (F + "truba-posle", None, "Обработка данных"),
    "prilozhenie": ("phone", None, "Приложение на телефон"),
}
for k, n in (("uslugi-livnevka", "livnevka"), ("uslugi-gidrodinamicheskaya-promyvka", "gidroprommyvka")):   # своё фото, как только появится в images/photos
    if (ROOT / f"images/photos/{n}.jpg").exists(): B[k] = (F + n, None, B[k][2])
for d in DISTRICTS + [KOSSHY]: k = "rajony-" + d["slug"]; B[k] = (*B[k][:2], f'Прочистка канализации {d["v"]}')
CSS = FONT + f"""*{{margin:0;box-sizing:border-box}}body{{width:{W}px;height:{H}px;background:#0b3b33;color:#fff;overflow:hidden;position:relative;font-family:Xc;font-weight:800}}
.l{{position:absolute;left:48px;top:44px;height:92px}}
.t{{position:absolute;left:48px;bottom:44px;width:476px;height:410px;display:flex;align-items:flex-end}}
h1{{font-size:132px;line-height:.86;font-weight:800;hyphens:manual;text-wrap:balance}}
.p{{position:absolute;right:0;top:0;width:{PW}px;height:{H}px;background:#14594d;border-left:12px solid #ffd029;overflow:hidden}}
.p>img{{width:100%;height:100%;object-fit:cover;display:block}}
.s{{position:absolute;left:50%;top:0;bottom:0;width:8px;margin-left:-4px;background:#ffd029}}
.ph{{position:absolute;left:50%;top:44px;width:330px;margin-left:-165px;border:12px solid #071f1b;border-radius:46px;overflow:hidden;box-shadow:0 20px 60px rgba(0,0,0,.45)}}.ph img{{width:100%;display:block}}"""
FIT = """()=>{const h=document.querySelector('h1'),b=h.parentNode;let s=132;const bad=()=>h.scrollWidth>b.clientWidth||h.getBoundingClientRect().height>b.clientHeight;while(bad()&&s>60){s-=2;h.style.fontSize=s+'px'}return s}"""

def crop(name, box):
    im = Image.open(ROOT / "images" / f"{name}.jpg").convert("RGB")
    x0, y0, x1, y1 = box or (0, 0, *im.size); r = (PW - 12) / H; w, h = x1 - x0, y1 - y0
    if w / h > r: d = (w - h * r) / 2; x0, x1 = x0 + d, x1 - d
    else: d = (h - w / r) / 2; y0, y1 = y0 + d, y1 - d
    return im.crop((round(x0), round(y0), round(x1), round(y1))).resize(((PW - 12) * 2, H * 2), Image.LANCZOS)
def uri(im): q = io.BytesIO(); im.save(q, "JPEG", quality=92); return b64(q.getvalue(), "image/jpeg")
def picture(src, box, phone):
    if src == "phone": return f'<div class="ph"><img src="{phone}"></div>'
    if src == "split":
        a = crop(F + "truba-do", (43, 0, 967, 924)); b = crop(F + "truba-posle", (41, 35, 965, 959)); a.paste(b.crop((a.width // 2, 0, a.width, a.height)), (a.width // 2, 0)); return f'<img src="{uri(a)}"><i class="s"></i>'
    return f'<img src="{uri(crop(src, box))}">'

async def main():
    og = json.loads((ROOT / "src/og_list.json").read_text("utf-8"))
    miss = [k for k, _ in og.values() if k not in B]
    if miss: raise SystemExit("нет баннера для страниц: " + ", ".join(miss))
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(ROOT / "dist"))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await p.chromium.launch(); m = await b.new_page(viewport={"width": 390, "height": 800}, device_scale_factor=2)
        await m.goto(f"http://127.0.0.1:{srv.server_port}/", wait_until="networkidle"); await m.wait_for_timeout(600); phone = b64(await m.screenshot(type="jpeg", quality=92), "image/jpeg")
        pg = await b.new_page(viewport={"width": W, "height": H})
        for key, _ in og.values():
            src, box, title = B[key]
            title = re.sub(r"\b(и|в|о|на) ", "\\1\u00a0", title)
            await pg.set_content(f'<html lang="ru"><head><style>{CSS}</style></head><body><img class="l" src="{LOGO}"><div class="t"><h1>{title}</h1></div><div class="p">{picture(src, box, phone)}</div></body></html>')
            await pg.evaluate("document.fonts.ready"); await pg.evaluate("Promise.all([...document.images].map(i=>i.decode()))"); await pg.evaluate(FIT)
            await pg.screenshot(path=str(OUT / f"{key}.jpg"), type="jpeg", quality=86)
        await b.close()
    srv.shutdown(); print("og:", len(og))
asyncio.run(main())
