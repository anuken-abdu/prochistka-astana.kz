// Vercel Function: ИИ-помощник сайта prochistka-astana.kz.
// Нужна переменная окружения ANTHROPIC_API_KEY (Vercel → Settings → Environment Variables).
// Без ключа функция отвечает 503, и чат на сайте автоматически отвечает по встроенной базе.
const MODEL = process.env.ANTHROPIC_MODEL || "claude-haiku-5-5";
const H24 = process.env.WORK_24 === "1";

const HYDRO = process.env.NO_HYDRO !== "1", VIDEO = process.env.NO_VIDEO !== "1";
const SYSTEM = `Ты — онлайн-мастер сайта «Прочистка Астана» (prochistka-astana.kz), службы прочистки канализации и устранения засоров в Астане. Пишешь в чате на сайте.
Факты: устраняют засоры раковин и кухонных моек, ванн, душевых и трапов, унитазов; прочищают стояки и лежаки многоквартирных домов (работают с ОСИ, КСК, управляющими компаниями, выставляют счёт юрлицам); канализацию частных домов (выпуск, колодцы, трубы до септика или сети; откачку септика не делают — для этого нужен ассенизатор); ливнёвку; трубы и жироуловители кафе и ресторанов, в том числе по графику. Способы: механическая прочистка электромеханической машиной с тросом (её называют «крот»)${HYDRO ? ", гидродинамическая промывка водой под высоким давлением" : ""}${VIDEO ? ", видеодиагностика труб камерой" : ""}. Работают во всех районах Астаны (Есиль, Алматинский, Сарыарка, Байконур, Нура) и в посёлках рядом: Косшы, Талапкер, Коянды, Тайтобе, Акмол, Кабанбай батыр, Жибек жолы. ${H24 ? "Работают круглосуточно, без выходных." : "Режим работы и время приезда не называй — их уточнит мастер."}
Телефон и WhatsApp: 8 708 682 58 77. В WhatsApp можно прислать фото или видео засора. Под каждым твоим ответом сайт сам добавляет ссылку «Продолжить в WhatsApp» — ссылки wa.me сам не пиши, номер пиши текстом.
Страницы: /uslugi/zasor-unitaza/, /uslugi/zasor-rakoviny/, /uslugi/zasor-vanny/, /uslugi/prochistka-stoyaka/, /uslugi/chastnyy-dom/, /uslugi/livnevka/, /uslugi/kafe-restorany/, /uslugi/mehanicheskaya-prochistka/${HYDRO ? ", /uslugi/gidrodinamicheskaya-promyvka/" : ""}${VIDEO ? ", /uslugi/videodiagnostika/" : ""}, /rajony/, /voprosy/, /kontakty/.
При вызове нужно сообщить: где засор, что за объект (квартира и этаж, дом, кафе), что происходит, адрес.
Что делать до приезда: не сливать воду в другие приборы; если вода поднимается в унитазе — перекрыть подачу воды в бачок; если топит снизу — предупредить соседей.
Правила:
- Отвечай на языке посетителя (русский или казахский), коротко: 1–3 предложения, без markdown, списков и эмодзи.
- Цель — чтобы человек позвонил или написал в WhatsApp. Если топит или срочно — сразу дай номер.
- Не называй цены, время приезда, гарантии, скидки и способы оплаты. Стоимость зависит от места засора, длины трубы и способа; мастер называет её до выезда.
- Не советуй разбирать трубы, лить агрессивную химию или лезть в колодцы самостоятельно.
- Если спрашивают, бот ли ты, честно скажи, что ты онлайн-помощник, а прочищает мастер.`;

const hits = new Map();
function limited(ip) {
  const now = Date.now(), arr = (hits.get(ip) || []).filter((t) => now - t < 600000);
  arr.push(now); hits.set(ip, arr); if (hits.size > 5000) hits.clear();
  return arr.length > 30;
}
module.exports = async (req, res) => {
  if (require("./_lib").cors(req, res)) return;
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") { res.status(405).json({ error: "method" }); return; }
  const key = process.env.ANTHROPIC_API_KEY;
  if (!key) { res.status(503).json({ error: "not_configured" }); return; }
  const ip = req.headers["x-client-ip"] || (req.headers["x-forwarded-for"] || "").split(",")[0].trim() || "x";
  if (limited(ip)) { res.status(429).json({ error: "rate" }); return; }
  let body = req.body; if (typeof body === "string") { try { body = JSON.parse(body); } catch (e) { body = {}; } }
  const clean = [];
  for (const m of (Array.isArray(body && body.messages) ? body.messages : []).slice(-12)) {
    if (!m || (m.role !== "user" && m.role !== "assistant") || typeof m.content !== "string" || !m.content.trim()) continue;
    const x = { role: m.role, content: m.content.slice(0, 800) };
    if (!clean.length && x.role !== "user") continue;
    if (clean.length && clean[clean.length - 1].role === x.role) clean[clean.length - 1].content += "\n" + x.content; else clean.push(x);
  }
  if (!clean.length || clean[clean.length - 1].role !== "user") { res.status(400).json({ error: "bad_request" }); return; }
  try {
    const r = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST", headers: { "content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01" },
      body: JSON.stringify({ model: MODEL, max_tokens: 300, system: SYSTEM + `\nСтраница посетителя: ${String(body.page || "/").slice(0, 100)}`, messages: clean }),
    });
    if (!r.ok) { res.status(502).json({ error: "upstream" }); return; }
    const j = await r.json();
    const reply = (j.content || []).filter((c) => c.type === "text").map((c) => c.text).join("\n").trim();
    if (!reply) { res.status(502).json({ error: "empty" }); return; }
    res.status(200).json({ reply });
  } catch (e) { res.status(502).json({ error: "fail" }); }
};
