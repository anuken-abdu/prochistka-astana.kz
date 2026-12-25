# -*- coding: utf-8 -*-
"""Генератор сайта прочистки канализации: python3 src/build.py → dist/"""
import html, json, pathlib, shutil, datetime, hashlib, urllib.parse
from data import *
import art

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
VER = datetime.datetime.now().strftime("%y%m%d%H%M")
TODAY = datetime.date.today().isoformat()
E = lambda s: html.escape(str(s), quote=True)
INDEXNOW_KEY = "pa" + hashlib.md5(SITE.encode()).hexdigest()[:26]
WA_URL = lambda t=WA_TEXT: f"https://wa.me/{WA}?text=" + urllib.parse.quote(t)
PHOTOS = json.loads((ROOT / "assets" / "img" / "ph" / "sizes.json").read_text()) if (ROOT / "assets" / "img" / "ph" / "sizes.json").exists() else {}

P = {
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "chev": '<path d="M6 9l6 6 6-6"/>',
    "up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "back": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "head": '<path d="M4 13v-1a8 8 0 0 1 16 0v1"/><path d="M4 13a2 2 0 0 1 2-2h1v6H6a2 2 0 0 1-2-2zM20 13a2 2 0 0 0-2-2h-1v6h1a2 2 0 0 0 2-2z"/><path d="M18 17c0 2-2 3-5 3h-1"/><circle cx="12" cy="10" r="2.6"/><path d="M8.8 16.2a4.2 4.2 0 0 1 6.4 0"/>',
    "send": '<path d="M4 12l16-8-6 16-3-7z"/>',
    "drag": '<path d="M9 7l-5 5 5 5M15 7l5 5-5 5"/>',
}
WA_PATH = "M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"
def ic(n, cls="i"):
    if n == "wa": return f'<svg class="{cls} i-wa" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="{WA_PATH}"/></svg>'
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{P[n]}</g></svg>'

def real(name):
    return bool(PHOTOS.get(name)) and not PHOTOS[name].get("placeholder")

def photo(name, alt, sizes="(min-width: 1100px) 33vw, 92vw", cls="", eager=False):
    """Фото из assets/img/ph/{name}-{w}.webp; размеры — из sizes.json (делает src/photos.py)."""
    info = PHOTOS.get(name)
    if not info: return ""
    ws, (w0, h0) = info["w"], info["size"]
    src = ", ".join(f"/assets/img/ph/{name}-{w}.webp?v={VER} {w}w" for w in ws)
    mid = ws[min(1, len(ws) - 1)]
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img class="{cls}" src="/assets/img/ph/{name}-{mid}.webp?v={VER}" srcset="{src}" sizes="{sizes}" width="{w0}" height="{h0}" alt="{E(alt)}" {load}>'

def logo():
    return f'<a class="logo" href="/" aria-label="{BRAND} — на главную"><img src="/assets/img/logo.webp?v={VER}" width="746" height="180" alt="{BRAND}"></a>'

NAV = [("/uslugi/", "Услуги"), ("/kak-prochishchaem/", "Как прочищаем"), ("/rajony/", "Районы"), ("/voprosy/", "Вопросы"), ("/kontakty/", "Контакты")]

def cta(cls=""):
    return f'''<div class="cta {cls}"><a class="btn btn-o" href="tel:{TEL}" data-ev="call" aria-label="Позвонить {PHONE_LOCAL}">{ic("phone")}<span>{PHONE_LOCAL}</span></a><a class="btn btn-w" href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">{ic("wa")}<span>WhatsApp</span></a></div>'''

def header(cur):
    items = "".join(f'<li><a href="{h}"{" aria-current=page" if h == cur else ""}>{n}</a></li>' for h, n in NAV)
    return f'''<a class="skip" href="#main">Перейти к содержанию</a>
<header class="hdr"><div class="wrap hdr-in">{logo()}
<nav class="nav" id="nav" aria-label="Основное меню"><ul>{items}</ul></nav>
<a class="hdr-ph" href="tel:{TEL}" data-ev="call">{ic("phone")}<span>{PHONE_LOCAL}</span></a>
<button class="burger" type="button" aria-label="Меню" aria-controls="nav" aria-expanded="false">{ic("menu", "i i-o")}{ic("close", "i i-c")}</button></div></header>'''

def footer():
    svc = "".join(f'<li><a href="/uslugi/{s["slug"]}/">{s["short"]}</a></li>' for s in SERVICES)
    dis = "".join(f'<li><a href="/rajony/{d["slug"]}/">{d["name"][0].upper() + d["name"][1:]}</a></li>' for d in DISTRICTS) + f'<li><a href="/rajony/{KOSSHY["slug"]}/">Косшы</a></li>'
    pages = "".join(f'<li><a href="{h}">{n}</a></li>' for h, n in NAV)
    return f'''<footer class="ftr"><div class="wrap">
<div class="ftr-top"><div><p class="ftr-k">Звоните мастеру</p><a class="ftr-tel" href="tel:{TEL}" data-ev="call">{PHONE_LOCAL}</a></div><p class="ftr-s">{HOURS + ". " if HOURS else ""}Прочистка канализации {CITY_IN} и посёлках рядом: {", ".join(SUBURBS[:4])}.</p></div>
<div class="ftr-g"><div class="f-col"><h4>Услуги</h4><ul>{svc}</ul></div>
<div class="f-col"><h4>Районы</h4><ul>{dis}</ul></div>
<div class="f-col"><h4>Сайт</h4><ul>{pages}<li><a href="/prilozhenie/" data-install>Скачать приложение</a></li><li><a href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">WhatsApp</a></li>{f'<li><a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram {INSTAGRAM_NICK}</a></li>' if INSTAGRAM else ""}</ul></div></div>
<div class="ftr-b">{logo()}<span>© {datetime.date.today().year} {BRAND}</span><a href="/politika/">Политика конфиденциальности</a><a href="{DEV_URL}" target="_blank" rel="noopener">Разработка и продвижение {DEV_NAME}</a></div></div></footer>
<div class="fl" aria-label="Навигация по странице"><button class="fl-b fl-back" type="button" aria-label="Назад" hidden>{ic("back")}</button><button class="fl-b fl-top" type="button" aria-label="Наверх" hidden>{ic("up")}</button></div>
<div class="fab"><a class="fab-b fab-wa" href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa" aria-label="Написать в WhatsApp">{ic("wa")}<span>WhatsApp</span></a><a class="fab-b fab-tel" href="tel:{TEL}" data-ev="call" aria-label="Позвонить {PHONE_LOCAL}">{ic("phone")}<span>Позвонить</span></a><button class="fab-b fl-chat" type="button" aria-label="Онлайн-мастер: задать вопрос" aria-controls="chat" aria-expanded="false">{ic("head")}<span>Спросить мастера</span></button></div>
<section class="chat" id="chat" role="dialog" aria-label="Онлайн-помощник" hidden><div class="chat-h"><span class="chat-av">{ic("head")}</span><b>Онлайн-мастер</b><small>Подскажет по засору и стоимости</small><button class="chat-x" type="button" aria-label="Закрыть чат">{ic("close")}</button></div>
<div class="chat-b" id="chatB" aria-live="polite"></div><div class="chat-q" id="chatQ"></div>
<form class="chat-f" id="chatF" autocomplete="off"><label class="sr" for="chatI">Ваш вопрос</label><input id="chatI" type="text" maxlength="500" placeholder="Опишите засор…"><button type="submit" aria-label="Отправить">{ic("send")}</button></form></section>'''

AREA = [{"@type": "City", "name": CITY}] + [{"@type": "Place", "name": s} for s in SUBURBS]
ORG = {"@context": "https://schema.org", "@type": "Plumber", "@id": SITE + "/#org", "name": BRAND,
       "url": SITE + "/", "telephone": PHONE, "image": SITE + "/assets/img/og/home.jpg", "logo": SITE + "/icon-512.png",
       "description": LEAD, "priceRange": "по запросу",
       "address": {"@type": "PostalAddress", "addressLocality": CITY, "addressCountry": "KZ"},
       "areaServed": AREA,
       "contactPoint": {"@type": "ContactPoint", "telephone": PHONE, "contactType": "customer service", "availableLanguage": ["ru", "kk"]},
       "knowsAbout": ["Прочистка канализации", "Устранение засоров", "Прочистка стояков"] + (["Гидродинамическая промывка"] if HAS_HYDRO else []) + (["Видеодиагностика труб"] if HAS_VIDEO else []),
       "sameAs": [f"https://wa.me/{WA}"] + ([INSTAGRAM] if INSTAGRAM else [])}
if WORK_24:
    ORG["openingHoursSpecification"] = {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}

def ld_crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + h} for i, (h, n) in enumerate(items)]}
def ld_faq(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
def ld_svc(name, desc, url, area=None):
    return {"@context": "https://schema.org", "@type": "Service", "name": name, "description": desc, "serviceType": "Прочистка канализации",
            "provider": {"@id": SITE + "/#org"}, "url": SITE + url, "areaServed": area or AREA}

OG = {}
PAGE_NAMES = {"/uslugi/": "все услуги", "/kak-prochishchaem/": "как прочищаем", "/rajony/": "районы", "/voprosy/": "вопросы", "/kontakty/": "контакты", "/prilozhenie/": "приложение",
              **{f"/uslugi/{x['slug']}/": x["short"].lower() for x in SERVICES}}

def page(url, title, desc, body, cur="", ld=(), crumbs=None, og=None, og_title=None):
    og = og or ("home" if url == "/" else url.strip("/").replace("/", "-"))
    if url not in ("/404/", "/offline/"): OG[url] = (og, og_title or title.split(" — ")[0].split(" | ")[0])
    lds = [ORG] + list(ld)
    if crumbs: lds.append(ld_crumbs([("/", "Главная")] + crumbs))
    if url == "/": lds.append({"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": SITE + "/", "inLanguage": "ru"})
    gtm = (f'<script async src="https://www.googletagmanager.com/gtm.js?id={GTM_ID}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());</script>') if GTM_ID else \
          (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GADS_ID}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GADS_ID}");</script>' if GADS_ID else "")
    cr = ""
    if crumbs:
        cr = '<nav class="crumbs" aria-label="Хлебные крошки"><ol><li><a href="/">Главная</a></li>' + "".join(
            f'<li><a href="{h}">{n}</a></li>' if i < len(crumbs) - 1 else f'<li aria-current="page">{n}</li>' for i, (h, n) in enumerate(crumbs)) + "</ol></nav>"
    body = body.replace("<!--CRUMBS-->", cr)
    cfg = json.dumps({"api": API, "ads": [GADS_ID, GADS_CALL_LABEL, GADS_WA_LABEL], "tel": TEL, "phone": PHONE_LOCAL, "wa": WA, "h24": WORK_24, "hydro": HAS_HYDRO, "video": HAS_VIDEO, "names": PAGE_NAMES}, ensure_ascii=False)
    full = SITE + url
    return f'''<!doctype html>
<html lang="ru"><head>{gtm}
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{full}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0b3b33"><meta name="geo.region" content="{GEO_REGION}"><meta name="geo.placename" content="{CITY}">
<meta property="og:type" content="website"><meta property="og:locale" content="ru_KZ"><meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{full}">
<meta property="og:image" content="{SITE}/assets/img/og/{og}.jpg?v={VER}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{E(title)}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="{BRAND}"><meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="preload" href="/assets/fonts/sofia-xc-cyrillic-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/sofia-sans-cyrillic-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/styles.css?v={VER}">
{"".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)}
</head><body>
{header(cur)}
<main id="main">
{body}
</main>
{footer()}
<script>window.PA={cfg};window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script><script defer src="/_vercel/insights/script.js"></script><script src="/assets/app.js?v={VER}" defer></script>
</body></html>'''

def write(url, content):
    p = DIST / "404.html" if url == "/404/" else (DIST / url.strip("/") / "index.html" if url != "/" else DIST / "index.html")
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content, encoding="utf-8")

# ---------- блоки ----------
def sec(title, inner, sub="", cls="", link=None, hid=""):
    lk = f'<a class="lnk" href="{link[1]}">{link[0]}{ic("arrow")}</a>' if link else ""
    return f'''<section class="sec {cls}"{f' id="{hid}"' if hid else ""}><div class="wrap"><div class="sec-h"><h2>{title}</h2>{f"<p>{sub}</p>" if sub else ""}{lk}</div>{inner}</div></section>'''

def spots():
    """Фото-карточки мест засора. Появляются сами, когда загружены все фото; до этого — список услуг."""
    have = [x for x in SPOTS if real(x[2])]
    if len(have) < 6: return svc_list()
    li = "".join(f'<li><a href="/uslugi/{slug}/">{photo(ph, f"{t}: прочистка засора {CITY_IN}", "(min-width: 1100px) 25vw, 46vw", "sp-img")}<span class="sp-t">{t}</span></a></li>' for slug, t, ph in have)
    if len(have) == 6: return f'<ul class="spots spots-3">{li}</ul>'   # фото ливнёвки ещё нет: ровная сетка 3 на 2
    li += '<li class="sp-more"><a href="/uslugi/"><span class="sp-big">Все услуги</span></a></li>'
    return f'<ul class="spots">{li}</ul>'

def finder():
    """Схема дома на первом экране: нажмите место засора."""
    first = "zasor-rakoviny"
    chips = "".join(f'<a href="/uslugi/{slug}/" data-s="{slug}"{" aria-current=true" if slug == first else ""}>{t}</a>' for slug, t, _ in SPOTS)
    pan = "".join(f'<div class="fd-p" data-p="{slug}"{"" if slug == first else " hidden"}><p>{SPOT_TEXT[slug]}</p><a class="lnk" href="/uslugi/{slug}/">{t if slug == "kafe-restorany" else SVC[slug]["short"]}{ic("arrow")}</a></div>' for slug, t, _ in SPOTS)
    return f'''<div class="fd" data-fd><div class="fd-c" role="group" aria-label="Где засор">{chips}</div><div class="fd-w"><div class="fd-s">{art.house(first, "", VER, "(min-width: 1081px) 54vw, (min-width: 768px) 94vw, 170vw", True, True)}<button class="h3-all" type="button" hidden>Весь дом</button></div><div class="fd-b" aria-live="polite">{pan}</div></div></div>'''

def svc_list(exclude=None):
    li = "".join(f'<li><a href="/uslugi/{s["slug"]}/"><b>{s["short"]}</b><span>{s["text"]}</span></a></li>' for s in SERVICES if s["slug"] != exclude)
    return f'<ul class="sl">{li}</ul>'

def signs():
    return '<ul class="signs">' + "".join(f'<li><b>{t}</b><p>{d}</p></li>' for t, d in SIGNS) + "</ul>"

def methods(draw=False):
    ph = {"mehanicheskaya-prochistka": "trosovaya-mashina", "gidrodinamicheskaya-promyvka": "gidroprommyvka", "videodiagnostika": "videodiagnostika"}
    if not real("gidroprommyvka"): ph["gidrodinamicheskaya-promyvka"] = "avtomobil"   # пока нет своего фото — машина с барабанами и насосом
    allp = not draw and all(real(ph[m["slug"]]) for m in METHODS)
    li = "".join(f'''<li><a href="/uslugi/{m["slug"]}/">{photo(ph[m["slug"]], m["full"], "(min-width: 1100px) 30vw, 92vw", "mt-img") if allp else art.method(m["slug"])}<b class="mt-t">{m["name"]}</b><span class="mt-n">{m["full"]}</span>
<span class="mt-r"><em>Когда</em>{m["when"]}</span><span class="mt-r"><em>Как</em>{m["how"]}</span><span class="mt-l">Подробнее{ic("arrow")}</span></a></li>''' for m in METHODS)
    return f'<ul class="mt mt-{len(METHODS)}">{li}</ul>'

def what_we_do(s):
    """Что делаем: пункты и фото рядом. 3D-схема при этом остаётся на первом экране страницы."""
    img = s["photo"] if real(s["photo"]) else "avtomobil" if s["photo"] == "gidroprommyvka" else ""
    if not real(img): return ck(s["points"])
    return f'<div class="two">{ck(s["points"])}<div class="two-p">{photo(img, s["name"], "(min-width: 1081px) 46vw, 94vw")}</div></div>'

def before_after():
    ok = real("truba-do") and real("truba-posle")
    after = photo("truba-posle", "Канализационная труба после прочистки: чистые стенки", "(min-width: 1100px) 60vw, 94vw", "ba-img") if ok else art.ring(False)
    before = photo("truba-do", "Канализационная труба до прочистки: жир и отложения", "(min-width: 1100px) 60vw, 94vw", "ba-img") if ok else art.ring(True)
    return f'''<div class="ba" data-ba><div class="ba-in">{after}
<div class="ba-top">{before}</div>
<span class="ba-lb ba-l">До</span><span class="ba-lb ba-r">После</span>
<input class="ba-rng" type="range" min="0" max="100" value="50" aria-label="Сравнить трубу до и после прочистки"><span class="ba-h" aria-hidden="true">{ic("drag")}</span></div></div>'''

def steps():
    return '<ol class="st">' + "".join(f'<li><b>{t}</b><p>{d}</p></li>' for t, d in STEPS) + "</ol>"

def call_info():
    return '<dl class="ci">' + "".join(f'<div><dt>{t}</dt><dd>{d}</dd></div>' for t, d in CALL_INFO) + "</dl>"

def faq_html(faq):
    return '<div class="faq">' + "".join(f'<details><summary>{q}{ic("chev")}</summary><p>{a}</p></details>' for q, a in faq) + "</div>"

def ck(items):
    return '<ul class="ck">' + "".join(f'<li>{x}</li>' for x in items) + "</ul>"

def areas():
    d = "".join(f'<li><a href="/rajony/{x["slug"]}/"><b>{x["short"]}</b><span>{x["name"][0].upper() + x["name"][1:]}</span></a></li>' for x in DISTRICTS)
    d += f'<li><a href="/rajony/{KOSSHY["slug"]}/"><b>Косшы</b><span>Город рядом с Астаной</span></a></li>'
    return f'<ul class="ar">{d}</ul><p class="ar-s">Также выезжаем в {", ".join(SUBURBS[1:])} и другие посёлки рядом с Астаной.</p>'

def biz():
    items = [("prochistka-stoyaka", "ОСИ и КСК", "Стояки, лежаки и выпуски многоквартирных домов, срочные вызовы и работа по заявкам."),
             ("kafe-restorany", "Кафе и рестораны", "Трубы кухонь и жироуловители, профилактика по графику в нерабочие часы."),
             ("livnevka", "Жилые комплексы и объекты", "Ливнёвка, лотки и дренаж территории, подготовка к таянию снега.")]
    return '<ul class="biz">' + "".join(f'<li><a href="/uslugi/{s}/"><b>{t}</b><p>{d}</p><span class="mt-l">Подробнее{ic("arrow")}</span></a></li>' for s, t, d in items) + "</ul><p class=\"biz-s\">Работаем по договору и выставляем счёт юридическому лицу.</p>"

def band(title="Засор не ждёт", sub="Позвоните или пришлите фото в WhatsApp: подскажем, что делать, и назовём стоимость до выезда."):
    return f'''<section class="band"><div class="wrap band-in"><div><h2>{title}</h2><p>{sub}</p></div><div class="band-c"><a class="band-tel" href="tel:{TEL}" data-ev="call">{PHONE_LOCAL}</a><a class="btn btn-w" href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">{ic("wa")}<span>Прислать фото в WhatsApp</span></a></div></div></section>'''

DRAW = {"zasor-rakovina": "zasor-rakoviny", "zasor-unitaz": "zasor-unitaza", "zasor-vanna": "zasor-vanny", "stoyak": "prochistka-stoyaka", "chastnyy-dom": "chastnyy-dom",
        "livnevka": "livnevka", "kafe-zhirouloviteli": "kafe-restorany", "hero": None}
METH = {"trosovaya-mashina": "mehanicheskaya-prochistka", "gidroprommyvka": "gidrodinamicheskaya-promyvka", "videodiagnostika": "videodiagnostika"}

def ph(h1, lead, img=None, alt=""):
    pic = ""
    if img == "avtomobil" and not real(img): img = None
    if img in ("avtomobil", "oborudovanie") and real(img): pic = f'<div class="ph-pic{" ph-v" if img == "oborudovanie" else ""}">{photo(img, alt or h1, "(min-width: 1100px) 44vw, 92vw", "", True)}</div>'
    elif img in DRAW: pic = f'<div class="ph-pic ph-dr">{art.house(DRAW[img], E(alt or h1), VER, "(min-width: 1081px) 45vw, 94vw")}</div>'
    elif img in METH: pic = f'<div class="ph-pic ph-dr ph-m">{art.method(METH[img])}</div>'
    elif img: pic = f'<div class="ph-pic ph-dr ph-m">{"".join(art.method(m["slug"]) for m in METHODS)}</div>'
    return f'''<section class="ph{" ph-i" if pic else ""}"><div class="wrap ph-in"><div class="ph-t"><!--CRUMBS--><h1>{h1}</h1><p class="lead">{lead}</p>{cta()}</div>{pic}</div></section>'''

# ---------- страницы ----------
def build_home():
    wide = f'<section class="wide">{photo("hero", f"Прочистка канализации {CITY_IN}: шланг уходит в колодец во дворе жилого комплекса", "100vw")}</section>' if real("hero") else ""
    body = f"""<section class="hero"><div class="wrap hero-in">
<div class="hero-t"><h1>Прочистка канализации {CITY_IN}</h1>
<p class="hero-s">Пробиваем засоры в раковинах, ваннах, унитазах и стояках, прочищаем канализацию частных домов, ливнёвку и жироуловители кафе.{" Круглосуточно." if WORK_24 else ""}</p>
{cta("cta-l")}
<p class="hero-n">Пришлите фото или видео засора в WhatsApp, назовём стоимость до выезда.</p></div>
<div class="hero-pic"><h2 class="fd-h">Где засор? Нажмите на схеме</h2>{finder()}</div>
</div></section>
{sec("Признаки засора", signs(), "Чем раньше вызвать мастера, тем проще и дешевле прочистка.")}
{sec("Как прочищаем", methods(), "Способ подбираем под причину засора, а не наугад.", cls="sec-l", link=("Подробнее о способах", "/kak-prochishchaem/"))}
{sec("До и после", before_after(), "Сдвиньте ползунок: так выглядит труба до промывки и после." if HAS_HYDRO else "Сдвиньте ползунок: так выглядит труба до прочистки и после.", "sec-ba")}
{sec("Что прочищаем", spots(), "Квартиры, частные дома, жилые комплексы и заведения.", link=("Все услуги", "/uslugi/"))}
{wide}
{sec("Как работаем", steps(), "От звонка до свободного слива.", "sec-d")}
{sec("Для бизнеса", biz(), "ОСИ, КСК, кафе, рестораны и коммерческие объекты.")}
{sec("Районы", areas(), f"Выезжаем во все районы {CITY_GEN} и в посёлки рядом.")}
{sec("Что сказать при звонке", call_info(), "Так быстрее поймём, что случилось, и точнее назовём стоимость.")}
{sec("Вопросы", faq_html(FAQ[:6]), "", link=("Все вопросы", "/voprosy/"))}
{band()}"""
    write("/", page("/", f"Прочистка канализации {CITY_IN} — устранение засоров{', круглосуточно' if WORK_24 else ''}",
                    f"Прочистка канализации и устранение засоров {CITY_IN}: раковины, ванны, унитазы, стояки, частные дома, ливнёвка, кафе. {'Круглосуточно. ' if WORK_24 else ''}Тел. {PHONE_LOCAL}.",
                    body, "/", [ld_faq(FAQ[:6])], og_title=f"Прочистка канализации {CITY_IN}"))

def build_services():
    body = f"""{ph(f"Услуги по прочистке канализации {CITY_IN}", "Устраняем засоры в квартирах, частных домах, офисах, кафе и жилых комплексах.", "hero", f"Прочистка канализации {CITY_IN}")}
{sec("Что прочищаем", svc_list())}{sec("Как прочищаем", methods())}{sec("Как работаем", steps())}{band()}"""
    write("/uslugi/", page("/uslugi/", f"Услуги прочистки канализации {CITY_IN} — {BRAND}", f"Устранение засоров раковин, ванн и унитазов, прочистка стояков, канализации частных домов, ливнёвки и жироуловителей {CITY_IN}. Тел. {PHONE_LOCAL}.", body, "/uslugi/", crumbs=[("/uslugi/", "Услуги")], og_title="Услуги"))
    for s in SERVICES:
        url = f'/uslugi/{s["slug"]}/'
        fq = s["faq"] + FAQ[1:2] + FAQ[5:6]
        body = f"""{ph(s["name"], s["text"], s["photo"], s["name"])}
{sec("Что делаем", what_we_do(s))}{sec("Признаки засора", signs(), "", "sec-l")}{sec("Как работаем", steps())}
{sec("Что сказать при звонке", call_info())}{sec("Вопросы", faq_html(fq))}{sec("Другие услуги", svc_list(exclude=s["slug"]))}{band()}"""
        write(url, page(url, f'{s["name"]} — {BRAND}', f'{s["text"]} Тел. {PHONE_LOCAL}.', body, "/uslugi/",
                        [ld_svc(s["name"], s["text"], url), ld_faq(fq)], crumbs=[("/uslugi/", "Услуги"), (url, s["short"])], og_title=s["short"]))

def build_methods():
    fq = [("Какой способ выбрать?", "Выбирать не нужно: опишите засор, и мастер предложит способ. Пищевые пробки и волосы обычно пробивают тросом" + (", жир и ил на стенках лучше смывать водой под давлением" if HAS_HYDRO else "") + "."),
          ("Можно сочетать способы?", "Да, часто сначала пробивают пробку тросом" + (", потом промывают трубу" if HAS_HYDRO else "") + (" и проверяют камерой" if HAS_VIDEO else "") + ".")]
    body = f"""{ph("Как мы прочищаем канализацию", "Механика, вода под давлением и камера: под каждый засор свой инструмент." if HAS_HYDRO and HAS_VIDEO else "Под каждый засор свой инструмент.", "oborudovanie", "Оборудование для прочистки канализации")}
{sec("Способы", methods(draw=True))}{sec("До и после", before_after(), "Сдвиньте ползунок, чтобы сравнить.", "sec-ba")}{sec("Вопросы", faq_html(fq))}{band()}"""
    write("/kak-prochishchaem/", page("/kak-prochishchaem/", f"Способы прочистки канализации: трос{', гидропромывка' if HAS_HYDRO else ''}{', видеодиагностика' if HAS_VIDEO else ''} — {BRAND}",
                                      f"Как мы прочищаем канализацию {CITY_IN}: механическая прочистка тросом{', гидродинамическая промывка' if HAS_HYDRO else ''}{', видеодиагностика труб' if HAS_VIDEO else ''}. Тел. {PHONE_LOCAL}.", body, "/kak-prochishchaem/", [ld_faq(fq)], crumbs=[("/kak-prochishchaem/", "Как прочищаем")], og_title="Как прочищаем"))

def build_districts():
    body = f"""{ph(f"Прочистка канализации по районам {CITY_GEN}", f"Выезжаем во все районы {CITY_GEN} и в посёлки рядом с городом.")}
{sec("Районы", areas())}{sec("Что засорилось?", spots())}{band()}"""
    write("/rajony/", page("/rajony/", f"Прочистка канализации по районам {CITY_GEN} — {BRAND}", f"Устранение засоров во всех районах {CITY_GEN}: Есиль, Алматинский, Сарыарка, Байконур, Нура, а также Косшы и посёлки рядом. Тел. {PHONE_LOCAL}.", body, "/rajony/", crumbs=[("/rajony/", "Районы")], og_title="Районы"))
    for d in DISTRICTS + [dict(KOSSHY, name="Косшы", short="Косшы")]:
        url = f'/rajony/{d["slug"]}/'
        h1 = f'Прочистка канализации {d["v"]}' + ("" if d["slug"] == "kosshy" else f" {CITY_GEN}")
        lead = f'Устраняем засоры {d["po"]}: квартиры, частные дома, офисы и заведения. Раковины, унитазы, ванны, стояки, канализация домов и ливнёвка.'
        fq = [(f'Вы выезжаете {d["v"]}?', f'Да, работаем {d["po"]}. Назовите адрес и что засорилось, подскажем стоимость до выезда.')] + FAQ[1:2] + FAQ[5:6]
        body = f"""{ph(h1, lead)}
{sec("Что прочищаем", svc_list())}{sec("Как работаем", steps())}{sec("Вопросы", faq_html(fq))}{sec("Другие районы", areas())}{band()}"""
        write(url, page(url, f"{h1} — {BRAND}", f"{lead} Тел. {PHONE_LOCAL}.", body, "/rajony/",
                        [ld_svc(h1, lead, url, [{"@type": "Place", "name": d["name"]}]), ld_faq(fq)], crumbs=[("/rajony/", "Районы"), (url, d["short"])], og_title=d["short"]))

def build_misc():
    body = f"""{ph("Вопросы о прочистке канализации", f"Как вызвать мастера {CITY_IN}, от чего зависит стоимость и что сделать до его приезда.")}
{sec("Частые вопросы", faq_html(FAQ))}{sec("Что сказать при звонке", call_info())}{band()}"""
    write("/voprosy/", page("/voprosy/", f"Вопросы о прочистке канализации {CITY_IN} — {BRAND}", f"Ответы на частые вопросы: как вызвать мастера по засорам {CITY_IN}, стоимость, частные дома, ОСИ и кафе.", body, "/voprosy/", [ld_faq(FAQ)], crumbs=[("/voprosy/", "Вопросы")], og_title="Вопросы"))
    ct = f"""<dl class="ci ci-c"><div><dt>Телефон</dt><dd><a href="tel:{TEL}" data-ev="call">{PHONE_LOCAL}</a></dd></div>
<div><dt>WhatsApp</dt><dd><a href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">{PHONE_LOCAL}</a></dd></div>
{f'<div><dt>Instagram</dt><dd><a href="{INSTAGRAM}" target="_blank" rel="noopener">{INSTAGRAM_NICK}</a></dd></div>' if INSTAGRAM else ""}
{f'<div><dt>Режим работы</dt><dd>{HOURS}</dd></div>' if HOURS else ""}<div><dt>Где работаем</dt><dd>Все районы {CITY_GEN}, {", ".join(SUBURBS)}</dd></div></dl>"""
    body = f"""{ph("Контакты", "Звоните или пишите в WhatsApp. Можно сразу прислать фото или видео засора.", "avtomobil", "Служебный автомобиль с оборудованием для прочистки канализации")}
{sec("Связь", ct)}{sec("Что сказать при звонке", call_info())}{band()}"""
    write("/kontakty/", page("/kontakty/", f"Контакты: прочистка канализации {CITY_IN} — {PHONE_LOCAL}", f"Прочистка канализации {CITY_IN}: {PHONE_LOCAL}, WhatsApp. Все районы города и посёлки рядом.", body, "/kontakty/", crumbs=[("/kontakty/", "Контакты")], og_title="Контакты"))
    S = [("Какие данные мы получаем", "Сайт не собирает персональные данные через формы. Если вы звоните или пишете в WhatsApp, мы видим номер телефона и сообщения, которые вы отправляете, в том числе фото и видео."),
         ("Зачем", "Чтобы связаться с вами, уточнить детали и выполнить заказ."),
         ("Аналитика", "Сайт может использовать сервисы веб-аналитики, которые собирают обезличенные данные о посещениях и нажатиях. Их можно ограничить в настройках браузера."),
         ("Передача третьим лицам", "Мы не передаём ваши данные третьим лицам, кроме случаев, предусмотренных законодательством Республики Казахстан."),
         ("Обращения", f"По вопросам обработки данных звоните или пишите: {PHONE_LOCAL}.")]
    body = f"""<section class="ph ph-s"><div class="wrap ph-in"><div class="ph-t"><!--CRUMBS--><h1>Политика конфиденциальности</h1><p class="lead">Как сайт {DOMAIN} обрабатывает данные посетителей.</p></div></div></section>
<section class="sec"><div class="wrap prose">{"".join(f"<h2>{h}</h2><p>{t}</p>" for h, t in S)}</div></section>"""
    write("/politika/", page("/politika/", f"Политика конфиденциальности — {BRAND}", f"Политика обработки данных посетителей сайта {DOMAIN}.", body, crumbs=[("/politika/", "Политика конфиденциальности")], og_title="Политика конфиденциальности"))
    inst = [("Android", "Нажмите «Установить приложение» и подтвердите. Если кнопка не сработала, откройте меню Chrome и выберите «Установить приложение» или «Добавить на главный экран»."),
            ("iPhone", "Откройте сайт в Safari, нажмите «Поделиться» внизу экрана, выберите «На экран Домой» и «Добавить»."),
            ("Компьютер", "В Chrome или Edge нажмите значок установки справа в адресной строке или выберите в меню «Установить».")]
    body = f"""<section class="ph"><div class="wrap ph-in"><div class="ph-t"><!--CRUMBS--><h1>Приложение «{BRAND}»</h1><p class="lead">Иконка на главном экране телефона: звонок мастеру, WhatsApp для фото засора и онлайн-помощник в одно касание. Бесплатно, прямо с сайта, без Play Market и App Store.</p>
<p class="inst"><button class="btn btn-o" type="button" data-install><span>Установить приложение</span>{ic("arrow")}</button></p></div></div></section>
{sec("Как установить", '<dl class="ci">' + "".join(f'<div class="ins"><dt>{a}</dt><dd>{d}</dd></div>' for a, d in inst) + "</dl>")}
{sec("Что внутри", ck(["Звонок мастеру в одно касание", "WhatsApp, чтобы сразу прислать фото или видео засора", "Онлайн-помощник: подскажет, что делать, пока едет мастер", "Услуги, районы и контакты", "Открывается с главной страницы, просмотренные страницы доступны даже без интернета"]))}{band()}"""
    write("/prilozhenie/", page("/prilozhenie/", f"Приложение «{BRAND}» — прочистка канализации {CITY_IN}", f"Установите приложение на телефон: звонок мастеру, WhatsApp для фото засора и онлайн-помощник. Бесплатно, прямо с сайта.", body, crumbs=[("/prilozhenie/", "Приложение")], og_title="Приложение"))
    body = f"""<section class="ph ph-s"><div class="wrap ph-in"><div class="ph-t"><h1>Нет подключения к интернету</h1><p class="lead">Проверьте связь и обновите страницу. Позвонить мастеру можно и без интернета.</p>{cta()}</div></div></section>"""
    write("/offline/", page("/offline/", f"Нет связи — {BRAND}", "Нет подключения к интернету.", body, og="home").replace('content="index,follow,max-image-preview:large"', 'content="noindex"'))
    body = f"""<section class="ph ph-s"><div class="wrap ph-in"><div class="ph-t"><h1>Страница не найдена</h1><p class="lead">Возможно, она переехала. Засор не ждёт, звоните.</p>{cta()}</div></div></section>{sec("Что засорилось?", spots())}"""
    write("/404/", page("/404/", f"Страница не найдена — {BRAND}", "Страница не найдена.", body, og="home").replace('content="index,follow,max-image-preview:large"', 'content="noindex"'))

SW_JS = """const C = "pa-__VER__";
const CORE = ["/", "/offline/", "/assets/styles.css?v=__VER__", "/assets/app.js?v=__VER__"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(C).then((c) => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== C).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin || u.pathname.startsWith("/api/") || u.pathname.startsWith("/stats/")) return;
  if (r.mode === "navigate") {
    e.respondWith(fetch(r).then((res) => { if (res.ok) { const cp = res.clone(); caches.open(C).then((c) => c.put(r, cp)); } return res; })
      .catch(() => caches.match(r).then((m) => m || caches.match("/offline/"))));
    return;
  }
  if (u.pathname.startsWith("/assets/")) {
    e.respondWith(caches.match(r).then((m) => m || fetch(r).then((res) => { if (res.ok) { const cp = res.clone(); caches.open(C).then((c) => c.put(r, cp)); } return res; })));
  }
});
"""

def build_meta():
    urls = [u for u in OG if u != "/404/"]
    sm = "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><priority>{'1.0' if u == '/' else '0.8'}</priority></url>\n" for u in urls)
    (DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}</urlset>\n', encoding="utf-8")
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Bingbot", "YandexBot"]
    (DIST / "robots.txt").write_text("User-agent: *\nAllow: /\nDisallow: /stats/\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    ll = [f"# {BRAND}", "", f"> {LEAD}", "", "## Главное",
          f"- Город: {CITY} (Казахстан), все районы: " + ", ".join(d["short"] for d in DISTRICTS) + f"; посёлки рядом: {', '.join(SUBURBS)}",
          f"- Телефон: {PHONE_LOCAL} ({PHONE}), WhatsApp: https://wa.me/{WA} (можно прислать фото или видео засора)"] + ([f"- Instagram: {INSTAGRAM}"] if INSTAGRAM else []) + ([f"- Режим работы: {HOURS}"] if HOURS else []) + [
          "- Способы: " + "; ".join(f"{m['full']} ({m['when']})" for m in METHODS),
          "- Стоимость: зависит от места засора, длины трубы и способа прочистки; называют по телефону или в WhatsApp до выезда",
          "- Работают с ОСИ, КСК, кафе и ресторанами, выставляют счёт юридическим лицам",
          "", "## Услуги"] + [f"- [{s['short']}]({SITE}/uslugi/{s['slug']}/): {s['text']}" for s in SERVICES] + \
         ["", "## Районы"] + [f"- [{d['name']}]({SITE}/rajony/{d['slug']}/)" for d in DISTRICTS] + [f"- [Косшы]({SITE}/rajony/kosshy/)", "",
         "## Признаки засора"] + [f"- {t}: {d}" for t, d in SIGNS] + ["", "## Что сказать при звонке"] + [f"- {t}: {d}" for t, d in CALL_INFO] + ["", "## Частые вопросы"] + [f"- {q} {a}" for q, a in FAQ]
    (DIST / "llms.txt").write_text("\n".join(ll) + "\n", encoding="utf-8")
    (DIST / "site.webmanifest").write_text(json.dumps({
        "id": "/", "name": f"{BRAND} — прочистка канализации", "short_name": BRAND, "lang": "ru",
        "description": f"Прочистка канализации {CITY_IN}: звонок мастеру, WhatsApp для фото засора, онлайн-помощник.",
        "start_url": "/?source=app", "scope": "/", "display": "standalone", "orientation": "portrait",
        "background_color": "#0b3b33", "theme_color": "#0b3b33", "categories": ["business", "utilities"],
        "icons": [{"src": f"/icon-192.png?v={VER}", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                  {"src": f"/icon-512.png?v={VER}", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                  {"src": f"/icon-maskable-512.png?v={VER}", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
        "shortcuts": [{"name": "Онлайн-мастер", "short_name": "Мастер", "url": "/?chat=1"},
                      {"name": "Засор унитаза", "short_name": "Унитаз", "url": "/uslugi/zasor-unitaza/"},
                      {"name": "Частный дом", "short_name": "Дом", "url": "/uslugi/chastnyy-dom/"},
                      {"name": "Контакты", "short_name": "Контакты", "url": "/kontakty/"}]}, ensure_ascii=False), encoding="utf-8")
    (DIST / "sw.js").write_text(SW_JS.replace("__VER__", VER), encoding="utf-8")
    (DIST / "stats").mkdir(parents=True, exist_ok=True)
    names = json.dumps({u: v[1] for u, v in OG.items()}, ensure_ascii=False)
    (DIST / "stats" / "index.html").write_text((ROOT / "src" / "stats.html").read_text(encoding="utf-8").replace("/*PAGES*/{}", names), encoding="utf-8")
    (ROOT / "src" / "og_list.json").write_text(json.dumps(OG, ensure_ascii=False, indent=1), encoding="utf-8")

def build_assets():
    shutil.copytree(ROOT / "assets", DIST / "assets", dirs_exist_ok=True)
    (DIST / "assets" / "app.js").write_text((ROOT / "src" / "app.js").read_text(encoding="utf-8").replace("__AREAS__", json.dumps({k: list(v) for k, v in art.AREAS.items()})), encoding="utf-8")
    for f in ("favicon.ico", "favicon-32.png", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png"):
        if (ROOT / "assets" / f).exists(): shutil.copy(ROOT / "assets" / f, DIST / f)

if __name__ == "__main__":
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir()
    build_assets(); build_home(); build_services(); build_methods(); build_districts(); build_misc(); build_meta()
    (DIST / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
    print("pages:", len(OG))
