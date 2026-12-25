# -*- coding: utf-8 -*-
"""Фото сайта: images/photos/<имя>.jpg|png → assets/img/ph/<имя>-<ширина>.webp + sizes.json.
Пока фото нет, на его месте сайт сам показывает рисованную схему (src/art.py)."""
import json, pathlib
from PIL import Image, ImageOps
R = pathlib.Path(__file__).resolve().parent.parent; SRC = R / "images" / "photos"; OUT = R / "assets" / "img" / "ph"; OUT.mkdir(parents=True, exist_ok=True)
SPEC = {  # имя: (пропорция w/h, ширины)
    "hero": (3 / 2, [640, 1000, 1500]), "avtomobil": (3 / 2, [640, 1000, 1500]), "oborudovanie": (2 / 3, [400, 700, 1000]),
    **{n: (1, [400, 700, 1000]) for n in ["zasor-rakovina", "zasor-unitaz", "zasor-vanna", "stoyak", "gidroprommyvka", "trosovaya-mashina", "videodiagnostika",
                                         "chastnyy-dom", "livnevka", "kafe-zhirouloviteli", "truba-do", "truba-posle"]}}
sizes = {}
CROP = {"truba-do": (43, 0, 967, 924), "truba-posle": (41, 35, 965, 959)}   # просветы обеих труб в одной точке для ползунка
for name, (ar, ws) in SPEC.items():
    src = next((p for p in [SRC / f"{name}.{e}" for e in ("jpg", "jpeg", "png", "webp")] if p.exists()), None)
    if not src: continue
    if src:
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        if name in CROP: im = im.crop(CROP[name])
        tw, th = im.size; cur = tw / th
        if abs(cur - ar) > .01:   # обрезка по центру до нужной пропорции
            if cur > ar: nw = round(th * ar); im = im.crop(((tw - nw) // 2, 0, (tw - nw) // 2 + nw, th))
            else: nh = round(tw / ar); im = im.crop((0, (th - nh) // 2, tw, (th - nh) // 2 + nh))
    ws2 = [w for w in ws if w <= im.width] or [im.width]
    if im.width < ws[-1]: ws2.append(im.width)
    for w in ws2:
        im.resize((w, round(w / ar)), Image.LANCZOS).save(OUT / f"{name}-{w}.webp", "WEBP", quality=80, method=6)
    sizes[name] = {"w": ws2, "size": [ws2[-1], round(ws2[-1] / ar)]}
(OUT / "sizes.json").write_text(json.dumps(sizes, indent=1))
print("photos:", len(sizes), "of", len(SPEC), "| нет:", ", ".join(n for n in SPEC if n not in sizes) or "все на месте")
