# -*- coding: utf-8 -*-
"""Схемы сайта: 3D-дом с канализацией, способы прочистки, труба до и после."""
import math, random

# 3D-дом в разрезе (рендер: tools/house3d.py). Место засора → область на схеме 960x690: x, y, ширина, высота
AREAS = {"zasor-vanny": (74, 94, 204, 190), "zasor-unitaza": (303, 94, 189, 196), "zasor-rakoviny": (74, 291, 204, 189), "kafe-restorany": (303, 291, 189, 246),
         "prochistka-stoyaka": (74, 94, 418, 300), "livnevka": (572, 414, 124, 198), "chastnyy-dom": (698, 232, 250, 382)}
W = (700, 1100, 1500, 1920)

def house(on=None, title="", ver="", sizes="100vw", eager=True, tap=False):
    """Дом с анимированной водой (src/app.js). on — выбранный засор, tap — можно нажимать на места."""
    def src(n): return f'src="/assets/img/dom/{n}-1100.webp?v={ver}" srcset="' + ", ".join(f"/assets/img/dom/{n}-{w}.webp?v={ver} {w}w" for w in W) + f'" sizes="{sizes}" width="1920" height="1380"'
    x, y, w, h = AREAS.get(on, (0, 0, 960, 690)); st = f"--x:{x/9.6:.2f}%;--yy:{y/6.9:.2f}%;--w:{w/9.6:.2f}%;--h:{h/6.9:.2f}%"
    csz = ", ".join(" ".join(q.split(" ")[:-1] + [f"{int(q.split(' ')[-1][:-2]) * .44:.0f}vw"]) for q in sizes.split(", "))
    alt = title or "Дом в разрезе: ванная, туалет, кухня, кафе, стояк, двор с ливнёвкой и частный дом"
    return f'''<div class="h3{" h3-on" if on else ""}{" h3-tap" if tap else ""}" data-h3 data-on="{on or ""}" style="{st}"><div class="h3-z"><img {src("chisto")} alt="{alt}" {'fetchpriority="high"' if eager else 'loading="lazy"'}><img class="h3-b" {src("zasor")} alt="" loading="lazy" decoding="async"><img class="h3-c" src="/assets/img/dom/stoyak-836.webp?v={ver}" srcset="/assets/img/dom/stoyak-440.webp?v={ver} 440w, /assets/img/dom/stoyak-836.webp?v={ver} 836w" sizes="{csz}" width="836" height="600" alt="" loading="lazy" decoding="async"><canvas aria-hidden="true"></canvas><span class="h3-f" aria-hidden="true"></span></div></div>'''

def _pipe(body, extra=""):
    return f'<svg class="mtd" viewBox="0 0 520 220" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false"><path class="g" d="M0 0H520V220H0Z"/><path class="w" d="M0 62H520V158H0Z"/>{extra}<path class="e" d="M0 56H520M0 164H520"/>{body}</svg>'

def method(slug):
    if slug == "mehanicheskaya-prochistka":
        coil = "M-10 110H232" + "".join(f"q8 -26 16 0t16 0" for _ in range(3))
        return _pipe(f'<path class="c" d="{coil}"/><path class="c h" d="M322 84L346 110L322 136M330 110H352"/>',
                     '<path class="b" d="M366 62H520V158H380C360 150 372 138 358 128C346 118 364 108 354 96C346 84 366 78 366 62Z"/>')
    if slug == "gidrodinamicheskaya-promyvka":
        jets = "".join(f'<path class="j" d="M{262} {110 + s*(15 - i*3)}L{176 - i*72} {110 + s*45}"/>' for i in range(2) for s in (-1, 1))
        return _pipe(f'<path class="hs2" d="M-10 110H262"/><path class="n" d="M262 94H306L326 110L306 126H262Z"/>{jets}',
                     '<path class="b" d="M330 62H520V84C490 92 470 78 440 88C410 98 380 76 330 62ZM330 158H520V132C492 126 470 142 438 134C404 126 378 146 330 158Z"/>')
    return _pipe('<path class="c" d="M-10 128H196"/><path class="n" d="M196 112H244V144H196Z"/><path class="l" d="M244 118L470 62V158L244 138Z"/><path class="k" d="M352 62L364 84L354 96L372 116"/>',
                 '<path class="b" d="M430 158C446 142 468 148 484 138C498 130 510 136 520 132V158Z"/>')

def ring(dirty):
    """Труба с торца: до прочистки — жир на стенках, после — чистый просвет."""
    cx, cy = 600, 338
    s = f'<svg class="ba-img" viewBox="0 0 1200 675" preserveAspectRatio="xMidYMid slice" role="img" aria-label="{"Труба до прочистки: просвет зарос жиром" if dirty else "Труба после прочистки: чистые стенки"}"><path fill="{"#cfd9cf" if dirty else "#dcece6"}" d="M0 0H1200V675H0Z"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="290" fill="#f7faf8"/><circle cx="{cx}" cy="{cy}" r="290" fill="none" stroke="#0b3b33" stroke-width="6"/><circle cx="{cx}" cy="{cy}" r="252" fill="#0b3b33"/>'
    if not dirty:
        for r, c in ((214, "#0f4a40"), (172, "#0b3b33"), (128, "#082e28")): s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>'
        y = cy + 176; h = math.sqrt(252**2 - 176**2)
        s += f'<path fill="#7fd6c2" d="M{cx-h:.0f} {y}Q{cx-h/2:.0f} {y-14} {cx} {y}T{cx+h:.0f} {y}A252 252 0 0 1 {cx-h:.0f} {y}Z"/>'
    else:
        rnd = random.Random(5)
        def blob(base, amp, n, seed):
            q = random.Random(seed); pts = []
            for i in range(n):
                a = 2 * math.pi * i / n; r = base + q.uniform(-amp, amp); pts.append((cx + 20 + r * math.cos(a), cy + 34 + r * math.sin(a)))
            m = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
            return f'M{m[-1][0]:.0f} {m[-1][1]:.0f}' + "".join(f'Q{pts[i][0]:.0f} {pts[i][1]:.0f} {m[i][0]:.0f} {m[i][1]:.0f}' for i in range(n)) + "Z"
        s += f'<circle cx="{cx}" cy="{cy}" r="252" fill="#c9a24a"/>'
        for b, a, n, sd, c in ((188, 26, 17, 3, "#b48c38"), (136, 26, 14, 8, "#94702a"), (84, 20, 11, 4, "#1c211c")): s += f'<path fill="{c}" d="{blob(b, a, n, sd)}"/>'
    return s + "</svg>"
