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

/* ---------- дом в разрезе: живая вода, засоры, выбор места ---------- */
(function () {
  "use strict";
  var AREAS = __AREAS__;
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  // ломаная со скруглёнными углами → точки через каждый пиксель схемы: [x, y, направление x, направление y]
  function path(p, r) {
    var o = [p[0]], i, t;
    for (i = 1; i < p.length - 1; i++) {
      var a = p[i - 1], b = p[i], c = p[i + 1], la = Math.hypot(a[0] - b[0], a[1] - b[1]), lc = Math.hypot(c[0] - b[0], c[1] - b[1]), q = Math.min(r, la / 2, lc / 2);
      var A = [b[0] + (a[0] - b[0]) / la * q, b[1] + (a[1] - b[1]) / la * q], C = [b[0] + (c[0] - b[0]) / lc * q, b[1] + (c[1] - b[1]) / lc * q];
      for (t = 0; t <= 1.001; t += .125) o.push([(1 - t) * (1 - t) * A[0] + 2 * (1 - t) * t * b[0] + t * t * C[0], (1 - t) * (1 - t) * A[1] + 2 * (1 - t) * t * b[1] + t * t * C[1]]);
    }
    o.push(p[p.length - 1]);
    var d = [];
    for (i = 1; i < o.length; i++) {
      var L = Math.hypot(o[i][0] - o[i - 1][0], o[i][1] - o[i - 1][1]), n = Math.max(1, Math.round(L)); if (L < .01) continue;
      for (t = 0; t < n; t++) d.push([o[i - 1][0] + (o[i][0] - o[i - 1][0]) * t / n, o[i - 1][1] + (o[i][1] - o[i - 1][1]) * t / n, (o[i][0] - o[i - 1][0]) / L, (o[i][1] - o[i - 1][1]) / L]);
    }
    return d;
  }
  var END = [[290, 552], [560, 552], [560, 626]];
  // k — чей засор останавливает поток, z — место пробки (от начала пути), n — струй, w — половина просвета
  var FLOWS = [
    { k: ["zasor-vanny", "prochistka-stoyaka"], p: [[215, 248], [215, 276], [290, 276]].concat(END), n: 26, w: 7, z: 88 },
    { k: ["zasor-unitaza", "prochistka-stoyaka"], p: [[340, 232], [340, 276], [290, 276]].concat(END), n: 34, w: 7, z: 92, burst: 1 },
    { k: ["zasor-rakoviny"], p: [[160, 404], [160, 431], [198, 431], [198, 410], [234, 410], [234, 464], [290, 464]].concat(END), n: 26, w: 5, z: 205 },
    { k: ["kafe-restorany"], p: [[404, 404], [404, 500]], n: 9, w: 7, z: 88 },
    { k: ["kafe-restorany"], p: [[424, 532], [424, 552], [560, 552], [560, 626]], n: 14, w: 6, z: 0 },
    { k: ["livnevka"], p: [[634, 474], [634, 626]], n: 13, w: 7, z: 108 },
    { k: ["chastnyy-dom"], p: [[800, 452], [800, 524], [730, 524], [730, 626]], n: 20, w: 7, z: 128 }
  ];
  FLOWS.forEach(function (f) { f.d = path(f.p, 22); });
  var TAPS = [[200, 349, 392, 1.5, ["zasor-rakoviny"]], [426, 342, 392, 1.5, ["kafe-restorany"]]];

  function rnd(a, b) { return a + Math.random() * (b - a); }
  function start(h) {
    var cv = h.querySelector("canvas"), c = cv.getContext("2d"), on = h.getAttribute("data-on"), vis = false, raf = 0, last = 0, T = 0, k = 1;
    h.pick = function (s) { on = s; };
    if (!c || calm) return;
    var drops = FLOWS.map(function (f) { var a = []; for (var i = 0; i < f.n; i++) a.push({ s: rnd(0, f.d.length), v: rnd(95, 170), l: rnd(9, 26), q: rnd(-1, 1), w: rnd(.7, 2.1), a: rnd(.18, .75) }); return a; });
    var river = []; for (var i = 0; i < 46; i++) river.push({ x: rnd(0, 960), y: Math.pow(Math.random(), 1.4) * 14, v: rnd(38, 74), l: rnd(14, 60), a: rnd(.12, .5), w: rnd(.7, 1.8) });
    var rain = []; for (i = 0; i < 80; i++) rain.push({ x: rnd(505, 980), y: rnd(-20, 440), v: rnd(420, 620), l: rnd(9, 20), a: rnd(.12, .42) });
    var rings = []; for (i = 0; i < 7; i++) rings.push({ t: rnd(0, 1), x: 0, y: 0 });
    var sh = []; for (i = 0; i < 26; i++) sh.push({ x: rnd(-11, 11), s: Math.random(), v: rnd(.9, 1.4) });
    function size() { var r = h.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, 2); cv.width = Math.round(r.width * d); cv.height = Math.round(r.width * d * 690 / 960); k = cv.width / 960; }
    // точка потока: в стояке вода идёт по стенкам, в горизонтальной трубе — по низу
    function at(f, s, q) { var p = f.d[Math.max(0, Math.min(f.d.length - 1, s | 0))], ax = Math.abs(p[2]), ay = Math.abs(p[3]); return [p[0] + q * f.w * ay, p[1] + (f.w * .45 + (q + 1) * f.w * .27) * ax]; }
    function line(a, b, m, w, col) { c.beginPath(); c.moveTo(a[0], a[1]); if (m) c.quadraticCurveTo(m[0], m[1], b[0], b[1]); else c.lineTo(b[0], b[1]); c.lineWidth = w; c.strokeStyle = col; c.stroke(); }
    function draw(dt) {
      T += dt; c.setTransform(k, 0, 0, k, 0, 0); c.clearRect(0, 0, 960, 690); c.lineCap = "round"; c.lineJoin = "round";
      FLOWS.forEach(function (f, i) {
        var stop = f.k.indexOf(on) > -1, D = f.d, n = D.length, e = 1, j;
        if (f.burst) { var u = T % 6.5; e = u < 2.6 ? Math.sin(u / 2.6 * Math.PI) : .06; }
        if (stop) {   // пробка: дальше просачиваются только капли
          if (on === "prochistka-stoyaka") { if (i) return; }
          var from = on === "prochistka-stoyaka" ? 224 : f.z, g = (T * .42 + i * .3) % 1, s = from + (n - from) * g * g;
          if (from < n) { var a0 = at(f, s, -.2), b0 = at(f, s - 7, -.2); line(b0, a0, null, 2.6, "rgba(205,190,140," + (.9 * (1 - g * .5)) + ")"); }
          return;
        }
        c.beginPath(); for (j = 0; j < n; j += 4) { var p = at(f, j, -.15 + .22 * Math.sin(j * .09 - T * 7)); j ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]); }
        c.lineWidth = f.w * 1.15; c.strokeStyle = "rgba(150,214,232," + (.2 * e) + ")"; c.stroke();
        c.lineWidth = f.w * .5; c.strokeStyle = "rgba(214,241,248," + (.16 * e) + ")"; c.stroke();
        drops[i].forEach(function (o) {
          var p = D[Math.min(n - 1, o.s | 0)]; o.s += o.v * (1 + 1.3 * Math.max(0, p[3])) * dt; if (o.s - o.l > n) { o.s = 0; o.q = rnd(-1, 1); }
          var tail = Math.max(0, o.s - o.l), head = Math.min(n - 1, o.s); if (head - tail < 2) return;
          line(at(f, tail, o.q), at(f, head, o.q), at(f, (tail + head) / 2, o.q), o.w, "rgba(240,251,255," + (o.a * e) + ")");
        });
      });
      // струи из кранов
      TAPS.forEach(function (t) {
        if (t[4].indexOf(on) > -1) { var g = (T * .7) % 1; line([t[0], t[1] + (t[2] - t[1]) * g * g], [t[0], t[1] + 4 + (t[2] - t[1] - 4) * g * g], null, 2, "rgba(225,244,250,.8)"); return; }
        c.beginPath(); for (var y = t[1]; y <= t[2]; y += 4) c.lineTo(t[0] + Math.sin(y * .35 - T * 22) * .5, y);
        c.lineWidth = t[3] * 2.3; c.strokeStyle = "rgba(176,224,238,.55)"; c.stroke(); c.lineWidth = t[3] * .8; c.strokeStyle = "rgba(255,255,255,.8)"; c.stroke();
      });
      if (on !== "zasor-vanny" && on !== "prochistka-stoyaka") sh.forEach(function (o) { o.s += o.v * dt; if (o.s > 1) { o.s = 0; o.x = rnd(-11, 11); } var y = 124 + 108 * o.s; line([152 + o.x * (1 + o.s * .5), y], [152 + o.x * (1 + o.s * .5), y + 7], null, .9, "rgba(222,243,250,.75)"); });
      // главный коллектор
      c.save(); c.beginPath(); c.rect(0, 641, 960, 20); c.clip();
      river.forEach(function (o) { o.x += o.v * dt; if (o.x - o.l > 960) { o.x = -5; } var y = 645 + o.y + Math.sin(o.x * .03 + o.y) * .9; line([o.x - o.l, y], [o.x, y], null, o.w, "rgba(240,252,255," + o.a + ")"); });
      c.beginPath(); for (var x = 0; x <= 960; x += 8) c.lineTo(x, 643 + Math.sin(x * .05 - T * 3) * .9 + Math.sin(x * .021 - T * 1.7) * .8); c.lineWidth = 1.6; c.strokeStyle = "rgba(255,255,255,.75)"; c.stroke();
      c.restore();
      // дождь — когда выбрана ливнёвка
      if (on === "livnevka") {
        rain.forEach(function (o) { o.y += o.v * dt; o.x -= o.v * dt * .12; if (o.y > 440) { o.y = rnd(-40, 0); o.x = rnd(512, 1010); } if (o.x > 516) line([o.x, o.y], [o.x - o.l * .12, o.y + o.l], null, 1.1, "rgba(214,236,242," + o.a + ")"); });
        rings.forEach(function (o) { o.t += dt * 1.5; if (o.t > 1) { o.t = 0; o.x = 634 + rnd(-44, 44); o.y = 433 + rnd(-7, 7); } if (!o.x) return; c.beginPath(); c.ellipse(o.x, o.y, 2 + 11 * o.t, .8 + 3 * o.t, 0, 0, 6.3); c.lineWidth = 1; c.strokeStyle = "rgba(235,248,250," + (.6 * (1 - o.t)) + ")"; c.stroke(); });
      }
    }
    function loop(t) { raf = 0; if (!vis || document.hidden) return; var dt = Math.max(0, Math.min(.05, (t - last) / 1000 || 0)); last = t; draw(dt); raf = requestAnimationFrame(loop); }
    function go() { if (!raf && vis && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(loop); } }
    size(); if (window.ResizeObserver) new ResizeObserver(size).observe(h); else window.addEventListener("resize", size);
    if (window.IntersectionObserver) new IntersectionObserver(function (e) { vis = e[e.length - 1].isIntersecting; go(); }).observe(h); else { vis = true; go(); }
    document.addEventListener("visibilitychange", go);
  }
  var each = function (q, fn, c) { Array.prototype.forEach.call((c || document).querySelectorAll(q), fn); };
  each("[data-h3]", start);

  each("[data-fd]", function (f) {
    var h = f.querySelector("[data-h3]"), z = h.querySelector(".h3-z"), all = f.querySelector(".h3-all"), tm = 0;
    function zoom(s) {   // на телефоне выбранное место приближается
      var a = s && window.innerWidth < 768 && AREAS[s];
      if (!a) { z.style.transform = ""; h.style.setProperty("--m", 1); all.hidden = true; return; }
      var m = Math.min(2.3, .92 * Math.min(960 / a[2], 690 / a[3])), x = Math.max(1 - m, Math.min(0, .5 - (a[0] + a[2] / 2) / 960 * m)), y = Math.max(1 - m, Math.min(0, .5 - (a[1] + a[3] / 2) / 690 * m));
      z.style.transform = "translate(" + x * 100 + "%," + y * 100 + "%) scale(" + m + ")"; h.style.setProperty("--m", m); all.hidden = false;
    }
    function pick(s) {
      if (h.getAttribute("data-on") !== s) {
        h.setAttribute("data-on", s); h.classList.add("h3-sw"); clearTimeout(tm);
        tm = setTimeout(function () { var a = AREAS[s]; h.style.setProperty("--x", a[0] / 9.6 + "%"); h.style.setProperty("--yy", a[1] / 6.9 + "%"); h.style.setProperty("--w", a[2] / 9.6 + "%"); h.style.setProperty("--h", a[3] / 6.9 + "%"); h.classList.remove("h3-sw"); h.classList.add("h3-on"); if (h.pick) h.pick(s); }, 140);
      }
      each(".fd-c a", function (a) { if (a.getAttribute("data-s") === s) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); }, f);
      each(".fd-p", function (p) { p.hidden = p.getAttribute("data-p") !== s; }, f);
      zoom(s);
    }
    h.addEventListener("click", function (e) {
      var r = z.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * 960, y = (e.clientY - r.top) / r.height * 690, hit = x > 272 && x < 308 && y < 560 ? "prochistka-stoyaka" : "";
      if (!hit) Object.keys(AREAS).forEach(function (s) { var a = AREAS[s]; if (s !== "prochistka-stoyaka" && x >= a[0] && x <= a[0] + a[2] && y >= a[1] && y <= a[1] + a[3]) hit = s; });
      if (hit) pick(hit);
    });
    all.addEventListener("click", function () { zoom(""); });
    each(".fd-c a", function (a) { a.addEventListener("click", function (e) { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); pick(a.getAttribute("data-s")); }); }, f);
  });
})();
