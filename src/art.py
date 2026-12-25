# -*- coding: utf-8 -*-
"""Рисованные схемы сайта: разрез дома с канализацией, способы прочистки, труба до и после."""
import math, random

# где засор: slug услуги → (труба до стояка, место пробки x,y, поворот, область нажатия x,y,w,h)
PIPES = {
    "zasor-vanny": ("M214 250V262H290", 250, 262, 0, (72, 96, 186, 170)),
    "zasor-unitaza": ("M352 246V262H290", 322, 262, 0, (322, 96, 170, 170)),
    "zasor-rakoviny": ("M168 402V420a13 13 0 0 0 26 0a13 13 0 0 1 26 0V452H290", 250, 452, 0, (72, 286, 186, 170)),
    "kafe-restorany": ("M404 404V486M404 520V542", 404, 470, 90, (322, 286, 170, 262)),
    "prochistka-stoyaka": ("M290 44V542H560V640", 290, 350, 90, (262, 40, 56, 500)),
    "livnevka": ("M634 470V640", 634, 560, 90, (590, 340, 88, 296)),
    "chastnyy-dom": ("M800 440V520H730V640", 764, 520, 0, (690, 236, 250, 400)),
}

def _fix(slug):
    """Прибор, который относится к засору."""
    return {
    "zasor-vanny": '<path d="M92 200H242V214C242 240 230 250 206 250H128C104 250 92 240 92 214Z"/><path d="M110 200V132A16 16 0 0 1 142 132V138"/><path d="M128 140H156"/><path class="d" d="M132 150V160M142 150V166M152 150V160"/>',
    "zasor-unitaza": '<path d="M432 150H468V206H432Z"/><path d="M336 204H432V214C432 230 414 238 398 240V262H352L356 240C342 236 336 224 336 204Z"/><path d="M332 204H434"/>',
    "zasor-rakoviny": '<path d="M88 386H250M100 386V452M240 386V452"/><path d="M138 386V398A6 6 0 0 0 144 404H194A6 6 0 0 0 200 398V386"/><path d="M212 386V356A14 14 0 0 0 184 356V364"/><path class="d" d="M184 370V380"/>',
    "kafe-restorany": '<path d="M336 386H488M348 386V452M476 386V452"/><path d="M380 386V398A6 6 0 0 0 386 404H422A6 6 0 0 0 428 398V386"/><path d="M440 386V366H472V386M434 366H478"/><path d="M344 312H480V326H344ZM366 326V338M412 326V338M458 326V338"/><rect class="box" x="372" y="486" width="64" height="34" rx="3"/><path d="M394 486V508"/>',
    "prochistka-stoyaka": '<path d="M276 392H304V416H276Z"/>',
    "livnevka": '<path d="M608 462H660V472H608Z"/><path d="M618 462V472M628 462V472M640 462V472M650 462V472"/><path class="d" d="M606 372L598 396M634 352L626 376M662 372L654 396M612 412L604 436M640 396L632 420M668 416L660 440"/>',
    "chastnyy-dom": '<path d="M700 460V346M920 460V346M684 354L810 254L936 354"/><path d="M866 292V262H886V308"/><path d="M838 460V384H882V460"/><path d="M728 376H778V412H728ZM753 376V412M728 394H778"/><path d="M786 440H814"/>',
    }[slug]

BLOB = "M-17 -9C-10 -14 -2 -8 5 -12C13 -15 19 -6 17 2C16 10 8 8 2 11C-6 14 -15 10 -18 3C-20 -2 -21 -6 -17 -9Z"

def house(on=None, title="", ids=""):
    """Разрез дома. on — выбранный засор. Приборы и трубы нажимаются (src/app.js)."""
    pipes = "".join(f'<path class="pp" d="{p[0]}"/>' for p in PIPES.values())
    inner = "".join(f'<path class="pi" d="{p[0]}"/>' for p in PIPES.values())
    flow = "".join(f'<path class="pf" d="{p[0]}"/>' for p in PIPES.values())
    main = 'M-20 640H980'
    g = ""
    order = ["prochistka-stoyaka"] + [k for k in PIPES if k != "prochistka-stoyaka"]
    for k in order:
        d, x, y, r, (hx, hy, hw, hh) = PIPES[k]
        g += (f'<g class="hs{" on" if k == on else ""}" data-s="{k}"><path class="pc" d="{d}"/><g class="fx">{_fix(k)}</g>'
              f'<g class="cl" transform="translate({x} {y}) rotate({r})"><path d="{BLOB}"/></g>'
              f'<rect class="ht" x="{hx}" y="{hy}" width="{hw}" height="{hh}"/></g>')
    return f'''<svg class="hsv" viewBox="0 0 960 690" role="img" aria-label="{title or "Схема канализации: квартиры, кафе, стояк, двор, ливнёвка и частный дом"}">
<path class="gr" d="M0 460H960V690H0Z"/><path class="bs" d="M60 460H500V566H60Z"/>
<path class="rm" d="M60 80H500V460H60Z"/>
<path class="wl" d="M60 566V80H500V566H60M60 270H500M60 460H500M44 80H516"/><path class="wl" d="M0 460H60M500 460H960"/>
<path class="wl t" d="M258 84V266M258 274V456M322 84V266M322 274V456"/>
<path class="aw" d="M500 300H552L540 336H500Z"/><path class="wl t" d="M514 300L510 336M528 300L522 336"/>
<path class="mh" d="M540 460H580V622H540ZM712 460H748V622H712Z"/><path class="wl" d="M532 458H588M704 458H756"/>
<path class="pp m" d="{main}"/>{pipes}<path class="pi m" d="{main}"/>{inner}<path class="pf m" d="{main}"/>{flow}
{g}</svg>'''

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
