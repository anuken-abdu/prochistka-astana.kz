/* Прочистка Астана: меню, «назад/наверх», онлайн-помощник, учёт звонков и WhatsApp в Google Ads */
(function () {
  "use strict";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var CFG = window.PA || {}, API = CFG.api || "", body = document.body;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- меню ---------- */
  var burger = $(".burger");
  function setNav(o) { body.classList.toggle("nav-open", o); if (burger) burger.setAttribute("aria-expanded", o ? "true" : "false"); }
  if (burger) burger.addEventListener("click", function () { setNav(!body.classList.contains("nav-open")); });
  $$(".nav a").forEach(function (a) { a.addEventListener("click", function () { setNav(false); }); });
  window.addEventListener("resize", function () { if (window.innerWidth > 1080) setNav(false); });

  /* ---------- конверсии ---------- */
  var ADS = CFG.ads || [], last = {};
  function conv(ev) {
    if (!window.gtag) return;
    var now = Date.now(); if (last[ev] && now - last[ev] < 1500) return; last[ev] = now;
    try {
      window.gtag("event", ev === "call" ? "phone_click" : "whatsapp_click", { transport_type: "beacon" });
      var label = ev === "call" ? ADS[1] : ADS[2];
      if (ADS[0] && label) window.gtag("event", "conversion", { send_to: ADS[0] + "/" + label, value: 1.0, currency: "USD", transport_type: "beacon" });
      // конверсия Google Ads по событию тега Google (ads_conversion_phone_call_lead)
      if (ev === "call") window.gtag("event", "ads_conversion_phone_call_lead", { transport_type: "beacon" });
    } catch (e) {}
  }
  /* ---------- отчёт о посетителях (Telegram) ---------- */
  var T0 = Date.now(), sent = {};
  var MDL = "", OV = "";
  // модель телефона Android (Chrome, Samsung Internet, Edge, Opera); iPhone определяется на сервере по размеру экрана
  try { if (navigator.userAgentData && navigator.userAgentData.getHighEntropyValues) navigator.userAgentData.getHighEntropyValues(["model", "platformVersion"]).then(function (v) { MDL = (v && v.model) || ""; OV = (v && v.platformVersion) || ""; }).catch(function () {}); } catch (e) {}
  function hit(t) {
    try {
      if (navigator.webdriver) return;
      var st = window.sessionStorage, ls = window.localStorage;
      if (t === "pv") { if (st.getItem("_pa")) return; st.setItem("_pa", "1"); ls.setItem("_pan", String((+ls.getItem("_pan") || 0) + 1)); }
      else { if (sent[t] && Date.now() - sent[t] < 60000) return; sent[t] = Date.now(); }
      var q = {}, u = new URLSearchParams(location.search);
      ["gclid", "gbraid", "wbraid", "utm_source", "utm_campaign", "source"].forEach(function (k) { var v = u.get(k); if (v) q[k] = v.slice(0, 80); });
      if (t === "pv") st.setItem("_paq", JSON.stringify({ q: q, r: document.referrer || "" }));
      var first = {}; try { first = JSON.parse(st.getItem("_paq") || "{}"); } catch (e) {}
      var data = JSON.stringify({ t: t, p: location.pathname, r: first.r || document.referrer || "", q: first.q || q, n: +ls.getItem("_pan") || 1, d: t === "pv" ? 0 : Math.round((Date.now() - T0) / 1000), m: MDL.slice(0, 60), ov: OV.slice(0, 12), sw: screen.width, sh: screen.height, dpr: window.devicePixelRatio || 1, tp: navigator.maxTouchPoints || 0 });
      if (navigator.sendBeacon) navigator.sendBeacon(API + "/api/hit/", new Blob([data], { type: "text/plain;charset=UTF-8" }));
      else fetch(API + "/api/hit/", { method: "POST", headers: { "content-type": "text/plain;charset=UTF-8" }, body: data, keepalive: true });
    } catch (e) {}
  }
  window.__hit = hit;
  // «новый посетитель» — только после действия живого человека: прокрутка, касание, клик, клавиша или движение мыши.
  // Роботы (проверки Google, превью ссылок) страницу только загружают, поэтому не попадают ни в Telegram, ни в статистику.
  (function () {
    var done = false, moves = 0, evs = ["scroll", "pointerdown", "touchstart", "keydown", "mousemove", "wheel"];
    function human(e) {
      if (done) return;
      if (e.type === "mousemove" && ++moves < 4) return;
      if (e.type === "scroll" && (window.scrollY || 0) < 30) return;
      if (Date.now() - T0 < 600) return;
      done = true; evs.forEach(function (n) { window.removeEventListener(n, human, true); });
      hit("pv");
    }
    evs.forEach(function (n) { window.addEventListener(n, human, { capture: true, passive: true }); });
  })();
  window.addEventListener("appinstalled", function () { hit("app"); });
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-ev]"); if (a) { conv(a.getAttribute("data-ev")); hit(a.getAttribute("data-ev")); }
  });

  /* ---------- назад / наверх ---------- */
  var bBack = $(".fl-back"), bTop = $(".fl-top");
  var inner = location.pathname !== "/";
  if (bBack) {
    bBack.hidden = !inner;
    bBack.addEventListener("click", function () {
      var same = false; try { same = document.referrer && new URL(document.referrer).host === location.host; } catch (e) {}
      if (same && history.length > 1) { history.back(); return; }
      var cr = $$(".crumbs a"); location.href = cr.length ? cr[cr.length - 1].getAttribute("href") : "/";
    });
  }
  if (bTop) bTop.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" }); });
  var tick = false;
  function onScroll() {
    tick = false;
    var y = window.pageYOffset || document.documentElement.scrollTop;
    if (bTop) bTop.hidden = y < 600;
    var end = y + window.innerHeight >= document.documentElement.scrollHeight - 160;
    body.classList.toggle("at-end", end && y > 300);
  }
  window.addEventListener("scroll", function () { if (!tick) { tick = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  /* приложение: установка с сайта */
  (function () {
    var all = function (q) { return Array.prototype.slice.call(document.querySelectorAll(q)); };
    var standalone = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
    var deferred = null, ios = /iphone|ipad|ipod/i.test(navigator.userAgent);
    var hide = function () { all("[data-install]").forEach(function (b) { (b.closest("li") || b).hidden = true; }); };
    if (standalone) hide();
    window.addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); deferred = e; });
    window.addEventListener("appinstalled", function () { deferred = null; hide(); });
    all("[data-install]").forEach(function (b) {
      b.addEventListener("click", function (e) {
        if (deferred) { e.preventDefault(); deferred.prompt(); deferred.userChoice.then(function () { deferred = null; }); }
        else if (b.tagName === "BUTTON") {
          var t = all(".ins")[ios ? 1 : 0];
          if (t) { t.scrollIntoView({ behavior: "smooth", block: "center" }); t.classList.add("ins-on"); setTimeout(function () { t.classList.remove("ins-on"); }, 2200); }
        }
      });
    });
    if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost"))
      window.addEventListener("load", function () { navigator.serviceWorker.register("/sw.js").catch(function () {}); });
  })();

  /* ================= онлайн-помощник ================= */
  var chat = $("#chat"), fab = $(".fl-chat"), cb = $("#chatB"), cq = $("#chatQ"), cf = $("#chatF"), ci = $("#chatI");
  if (!chat) return;
  var hist = [], started = false, busy = false, apiOk = true;
    var PH = CFG.phone || "", H24 = !!CFG.h24;

  function openChat() {
    if (!chat.hidden) return;
    hit("chat");
    chat.hidden = false; body.classList.add("chat-open"); fab.setAttribute("aria-expanded", "true");
    try { if (!(history.state && history.state.chat)) history.pushState({ chat: 1 }, ""); } catch (e) {}
    if (!started) { started = true; say("Здравствуйте! Я онлайн-мастер. Подскажу, что делать с засором и как мы его прочистим. Где не уходит вода: раковина, ванна, унитаз или что-то другое?", QUICK); }
    if (window.innerWidth > 767) setTimeout(function () { ci.focus(); }, 50);
  }
  function hideChat() { if (chat.hidden) return; chat.hidden = true; body.classList.remove("chat-open"); fab.setAttribute("aria-expanded", "false"); fab.focus(); }
  function closeChat() { if (chat.hidden) return; if (history.state && history.state.chat) history.back(); else hideChat(); }
  window.addEventListener("popstate", function () { if (!(history.state && history.state.chat)) hideChat(); });
  if (/[?&]chat=1/.test(location.search)) setTimeout(openChat, 300);
  fab.addEventListener("click", function () { chat.hidden ? openChat() : closeChat(); });
  $(".chat-x").addEventListener("click", closeChat);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") { setNav(false); closeChat(); } });

  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function linkify(s) {
    return esc(s).replace(/(\/(?:uslugi|rajony|kak-prochishchaem|voprosy|kontakty|prilozhenie)[a-z0-9\-\/]*)/g, function (u) { var n = (CFG.names || {})[u]; return '<a href="' + u + '">' + (n || u) + '</a>'; })
      .replace(/(8 708 682 58 77)/g, '<a href="tel:' + CFG.tel + '" data-ev="call">$1</a>');
  }
  function add(role, text) {
    var m = document.createElement("div"); m.className = "msg " + (role === "u" ? "msg-u" : "msg-b");
    m.innerHTML = role === "u" ? esc(text) : linkify(text);
    if (role !== "u" && hist.some(function (h) { return h.role === "user"; })) {
      $$(".msg-wa", cb).forEach(function (x) { x.remove(); });
      var a = document.createElement("a"); a.className = "msg-wa"; a.href = waHref(); a.target = "_blank"; a.rel = "noopener"; a.setAttribute("data-ev", "wa");
      a.textContent = "Продолжить в WhatsApp"; m.appendChild(a);
    }
    cb.appendChild(m); cb.scrollTop = cb.scrollHeight;
  }
  function dots() { var t = document.createElement("div"); t.className = "msg msg-b dots"; t.innerHTML = "<i></i><i></i><i></i>"; cb.appendChild(t); cb.scrollTop = cb.scrollHeight; return t; }
  function say(text, quick) {
    var t = dots();
    setTimeout(function () { t.remove(); add("b", text); hist.push({ role: "assistant", content: text }); setQuick(quick); }, Math.min(1300, 350 + text.length * 5));
  }
  var QUICK = ["Засор унитаза", "Не уходит вода в раковине", "Топит снизу", "Частный дом", "Сколько стоит?", "Что делать до приезда?"];
  function setQuick(list) {
    cq.innerHTML = "";
    (list || QUICK).forEach(function (q) { var b = document.createElement("button"); b.type = "button"; b.textContent = q; b.addEventListener("click", function () { ask(q); }); cq.appendChild(b); });
  }
  // WhatsApp из чата — с текстом разговора, чтобы диспетчер сразу видел детали
  // в конце переписки бот сам даёт ссылку на WhatsApp с текстом разговора — диспетчер сразу видит детали
  function waHref() {
    var u = hist.filter(function (h) { return h.role === "user"; }).map(function (h) { return h.content; }).join(". ");
    var t = "Здравствуйте! Нужно прочистить засор." + (u ? " " + u.slice(0, 600) : "");
    return "https://wa.me/" + CFG.wa + "?text=" + encodeURIComponent(t);
  }
  function ask(text) {
    text = String(text || "").trim(); if (!text || busy) return;
    add("u", text); hist.push({ role: "user", content: text }); cq.innerHTML = "";
    var local = kb(text);
    if (local && local.instant) return say(local.a, local.q);
    if (!apiOk) return say((local || FALLBACK).a, (local || FALLBACK).q);
    busy = true; var t = dots();
    var ctrl = window.AbortController ? new AbortController() : null, timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, 12000);
    fetch(API + "/api/chat/", { method: "POST", headers: { "content-type": "text/plain;charset=UTF-8" }, body: JSON.stringify({ messages: hist.slice(-12), page: location.pathname }), signal: ctrl ? ctrl.signal : undefined })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (j) { if (!j.reply) throw new Error("empty"); clearTimeout(timer); t.remove(); add("b", j.reply); hist.push({ role: "assistant", content: j.reply }); setQuick(local && local.q); busy = false; })
      .catch(function () { clearTimeout(timer); t.remove(); apiOk = false; busy = false; var r = local || FALLBACK; say(r.a, r.q); });
  }
  cf.addEventListener("submit", function (e) { e.preventDefault(); var v = ci.value; ci.value = ""; ask(v); });

  /* ---------- база ответов (работает и без ИИ) ---------- */
  var CALL = "Позвоните " + PH + " или напишите в WhatsApp по ссылке ниже: можно прислать фото или видео засора.";
  var FALLBACK = { a: "Точнее подскажет мастер. " + CALL + " Скажите, где засор, что за объект и адрес.", q: ["Сколько стоит?", "Что делать до приезда?"] };
  var HY = !!CFG.hydro, VI = !!CFG.video;
  var KB = [
    { k: ["привет", "здравств", "добрый", "салем", "сәлем"], instant: 1, a: "Здравствуйте! Расскажите, где засор и что происходит: вода уходит медленно, стоит или поднимается в другом приборе?" },
    { k: ["спасибо", "рахмет"], instant: 1, a: "Пожалуйста! Если нужно прочистить — " + CALL },
    { k: ["бот", "робот", "живой", "человек"], instant: 1, a: "Я онлайн-помощник сайта. Прочищает мастер, связаться с ним можно так: " + CALL },
    { k: ["срочно", "сейчас", "вызвать", "мастер", "приехать", "приедет", "быстро"], a: "Звоните прямо сейчас: " + PH + ". Скажите, где засор, этаж или частный дом и адрес. Фото или видео можно прислать в WhatsApp.", q: ["Сколько стоит?", "Что делать до приезда?"] },
    { k: ["стоим", "цена", "сколько стоит", "почем", "почём", "прайс", "тариф", "тенге", "₸", "дорого"], a: "Стоимость зависит от места засора, длины трубы и способа прочистки. Мастер назовёт её до выезда: " + PH + ". Быстрее всего прислать фото или видео в WhatsApp.", q: ["Засор унитаза", "Частный дом"] },
    { pri: 2, k: ["унитаз", "туалет"], a: "Засор унитаза пробиваем без снятия, а если в колено попал предмет, достаём его. Пока ждёте, не смывайте и не сливайте воду в ванну и раковину. Подробнее — /uslugi/zasor-unitaza/.", q: ["Сколько стоит?", "Что делать до приезда?"] },
    { pri: 2, k: ["раковин", "мойк", "кухн", "сифон"], a: "На кухне засор обычно из жира и остатков еды. Прочищаем сифон и трубу до стояка. Подробнее — /uslugi/zasor-rakoviny/.", q: ["Сколько стоит?", "Химия поможет?"] },
    { pri: 2, k: ["ванн", "душ", "трап", "волос"], a: "В ванне и душе пробки чаще из волос и мыла. Чистим сифон, трап и трубу до стояка. Подробнее — /uslugi/zasor-vanny/." },
    { pri: 3, k: ["топит", "снизу", "первый этаж", "подвал", "стояк", "лежак", "ревизи", "соседи"], a: "Если вода выходит снизу или стоит сразу в нескольких приборах, засор в стояке или лежаке. Это срочно: звоните " + PH + ". Работаем и с ОСИ, КСК. Подробнее — /uslugi/prochistka-stoyaka/." },
    { pri: 2, k: ["частн", "дом", "колод", "септик", "выпуск", "двор", "косшы", "талапкер", "коянды", "тайтобе", "акмол", "посел", "посёл"], a: "Прочищаем канализацию частных домов: выпуск, колодцы и трубы до септика или сети, выезжаем в Косшы, Талапкер, Коянды и другие посёлки. Откачку септика не делаем — нужен ассенизатор. Подробнее — /uslugi/chastnyy-dom/." },
    { pri: 2, k: ["замерз", "мороз", "лед", "лёд", "зимой"], a: "Если замёрзла труба канализации, расскажите, где она проходит и что происходит. Позвоните " + PH + ", подскажем, что можно сделать." },
    { k: ["ливн", "дожд", "лоток", "решетк", "решётк", "водосток", "дренаж"], a: "Прочищаем ливнёвку: лотки, решётки, трубы и колодцы. Подробнее — /uslugi/livnevka/." },
    { pri: 2, k: ["кафе", "ресторан", "столов", "жироулов", "кухня заведения", "общепит"], a: "Прочищаем трубы кухонь и чистим жироуловители, можем приезжать по графику в нерабочие часы и выставить счёт. Подробнее — /uslugi/kafe-restorany/." },
    { k: ["оси", "кск", "управляющ", "счет", "счёт", "юрлиц", "договор", "организац"], a: "Работаем с ОСИ, КСК и организациями: стояки, лежаки, ливнёвка. Можем выставить счёт юридическому лицу. " + CALL },
    { k: ["трос", "крот", "механич"], a: "«Кротом» часто называют машину для прочистки тросом: она вращает стальной трос с насадкой и пробивает засор. Подробнее — /uslugi/mehanicheskaya-prochistka/." },
    { k: ["промыв", "гидро", "давлен", "напор"], a: HY ? "Гидродинамическая промывка смывает жир и ил со стенок трубы водой под высоким давлением, засор после неё возвращается гораздо реже. Подробнее — /uslugi/gidrodinamicheskaya-promyvka/." : "Про промывку уточните у мастера: " + PH + "." },
    { k: ["камер", "видео", "диагност", "осмотр"], a: VI ? "Видеодиагностика показывает трубу изнутри: где пробка, провис или трещина. Полезна, если засор повторяется. Подробнее — /uslugi/videodiagnostika/." : "Про осмотр трубы уточните у мастера: " + PH + "." },
    { pri: 2, k: ["хими", "крот средств", "средство", "сода", "уксус", "кипяток", "вантуз"], a: "Химия и вантуз помогают при лёгком налёте у слива. Плотную пробку они не убирают, а агрессивная химия может повредить старые трубы. Если вода не уходит больше суток, лучше вызвать мастера." },
    { pri: 2, k: ["до приезда", "пока ждать", "что делать", "пока едет"], a: "Не сливайте воду в другие приборы, чтобы не подтопило. Если вода поднимается в унитазе, перекройте кран подачи воды в бачок. Если топит снизу, предупредите соседей." },
    { k: ["пахнет", "запах", "вонь", "булька"], a: "Запах и бульканье в сливе часто значат, что воде мешает пробка. Бывает и пересохший гидрозатвор. Мастер поймёт на месте: " + PH + "." },
    { k: ["ночь", "ночью", "круглосуточ", "выходн", "праздник", "график", "время работы", "до скольки"], a: H24 ? "Работаем круглосуточно, без выходных. " + CALL : "Время приезда уточните у мастера: " + PH + "." },
    { k: ["есиль", "алматинск", "сарыарк", "байконур", "нура", "левый берег", "правый берег", "район"], a: "Работаем во всех районах Астаны: Есиль, Алматинский, Сарыарка, Байконур, Нура. Подробнее — /rajony/." },
    { k: ["оплат", "kaspi", "каспи", "наличн", "перевод", "карт"], a: "Способ оплаты уточните у мастера: " + PH + "." },
    { k: ["номер", "телефон", "контакт", "whatsapp", "ватсап", "позвон"], instant: 1, a: "Телефон и WhatsApp: " + PH + ". Номер можно нажать, а ссылка на WhatsApp — ниже." },
  ];
  function kb(text) {
    var t = " " + text.toLowerCase().replace(/ё/g, "е") + " ", best = null, sc = 0;
    KB.forEach(function (it) { var s = 0; it.k.forEach(function (k) { if (t.indexOf(k.replace(/ё/g, "е")) > -1) s += k.length; }); s *= it.pri || 1; if (s > sc) { sc = s; best = it; } });
    return best ? { a: best.a, q: best.q, instant: best.instant } : null;
  }

})();

/* ---------- до и после ---------- */
(function () {
  Array.prototype.slice.call(document.querySelectorAll("[data-ba]")).forEach(function (b) {
    var r = b.querySelector(".ba-rng"), box = b.querySelector(".ba-in");
    if (!r || !box) return;
    var set = function () { box.style.setProperty("--p", r.value + "%"); };
    r.addEventListener("input", set); set();
  });
})();

/* ---------- схема дома: выбор места засора ---------- */
(function () {
  Array.prototype.slice.call(document.querySelectorAll("[data-fd]")).forEach(function (f) {
    var all = function (q) { return Array.prototype.slice.call(f.querySelectorAll(q)); };
    function pick(s) {
      all(".hs").forEach(function (g) { g.classList.toggle("on", g.getAttribute("data-s") === s); });
      all(".fd-c a").forEach(function (a) { if (a.getAttribute("data-s") === s) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
      all(".fd-p").forEach(function (p) { p.hidden = p.getAttribute("data-p") !== s; });
    }
    all(".hs").forEach(function (g) { g.addEventListener("click", function () { pick(g.getAttribute("data-s")); }); });
    all(".fd-c a").forEach(function (a) { a.addEventListener("click", function (e) { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); pick(a.getAttribute("data-s")); }); });
  });
})();
