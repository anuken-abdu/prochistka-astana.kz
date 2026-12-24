# -*- coding: utf-8 -*-
"""Фото сайта: images/photos/<имя>.jpg|png → assets/img/ph/<имя>-<ширина>.webp + sizes.json.
Пока фото нет, рисует заглушку нужных пропорций (на сайт их не выкладываем)."""
import json, pathlib
from PIL import Image, ImageDraw, ImageOps
R = pathlib.Path(__file__).resolve().parent.parent; SRC = R / "images" / "photos"; OUT = R / "assets" / "img" / "ph"; OUT.mkdir(parents=True, exist_ok=True)
SPEC = {  # имя: (пропорция w/h, ширины)
    "hero": (3 / 2, [640, 1000, 1500]), "avtomobil": (3 / 2, [640, 1000, 1500]), "oborudovanie": (2 / 3, [400, 700, 1000]),
    **{n: (1, [400, 700, 1000]) for n in ["zasor-rakovina", "zasor-unitaz", "zasor-vanna", "stoyak", "gidroprommyvka", "trosovaya-mashina", "videodiagnostika",
                                         "chastnyy-dom", "livnevka", "kafe-zhirouloviteli", "truba-do", "truba-posle"]}}
def placeholder(ar, name):
    w = 1500 if ar >= 1 else 1000; h = round(w / ar)
    im = Image.new("RGB", (w, h), (226, 229, 233)); d = ImageDraw.Draw(im)
    for x in range(0, w, 50): d.line([(x, 0), (x, h)], fill=(214, 218, 224))
    for y in range(0, h, 50): d.line([(0, y), (w, y)], fill=(214, 218, 224))
    y = h // 2; d.rectangle([0, y - 40, w, y + 40], fill=(35, 72, 245)); d.rectangle([w // 2 - 20, y - 60, w // 2 + 20, y + 60], fill=(255, 107, 26))
    return im
sizes = {}
for name, (ar, ws) in SPEC.items():
    src = next((p for p in [SRC / f"{name}.{e}" for e in ("jpg", "jpeg", "png", "webp")] if p.exists()), None)
    if src:
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        tw, th = im.size; cur = tw / th
        if abs(cur - ar) > .01:   # обрезка по центру до нужной пропорции
            if cur > ar: nw = round(th * ar); im = im.crop(((tw - nw) // 2, 0, (tw - nw) // 2 + nw, th))
            else: nh = round(tw / ar); im = im.crop((0, (th - nh) // 2, tw, (th - nh) // 2 + nh))
        ph = False
    else:
        im = placeholder(ar, name); ph = True
    ws2 = [w for w in ws if w <= im.width] or [im.width]
    for w in ws2:
        im.resize((w, round(w / ar)), Image.LANCZOS).save(OUT / f"{name}-{w}.webp", "WEBP", quality=80, method=6)
    sizes[name] = {"w": ws2, "size": [ws2[-1], round(ws2[-1] / ar)], "placeholder": ph}
(OUT / "sizes.json").write_text(json.dumps(sizes, indent=1))
print("photos:", sum(not v["placeholder"] for v in sizes.values()), "real,", sum(v["placeholder"] for v in sizes.values()), "placeholders")
