// Утренняя проверка погоды для службы прочистки канализации (Vercel Cron, около 06:00).
// В сильный мороз, ливень и весеннюю оттепель бот пишет, что вызовов будет больше, и советует поднять бюджет рекламы.
// Каждый день погода сохраняется, и со временем бот считает по своей статистике, во сколько раз больше обращений в непогоду.
// Ручная проверка: /api/cron/?key=ПАРОЛЬ_ПАНЕЛИ&force=1 (force — прислать сообщение даже в хорошую погоду).
const crypto = require("crypto");
const L = require("./_lib");

const CITY = process.env.WEATHER_CITY || "Астана";
const LAT = 51.13, LON = 71.43;
const eq = (a, b) => { const x = Buffer.from(String(a)), y = Buffer.from(String(b)); return x.length === y.length && crypto.timingSafeEqual(x, y); };
const deg = (v) => (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(Math.round(v)) + "°";

function judge(w, i) {
  const d = w.daily, r = [];
  const tmin = d.temperature_2m_min[i], tmax = d.temperature_2m_max[i], pr = d.precipitation_sum[i] || 0, sn = d.snowfall_sum[i] || 0;
  const month = +String(d.time[i]).slice(5, 7);
  if (tmin <= -25) r.push(`сильный мороз до ${deg(tmin)}: в частных домах может замёрзнуть канализация`);
  if (pr >= 10 && sn < 3) r.push(`ливень до ${Math.round(pr)} мм: ливнёвка и колодцы могут не справиться`);
  if (month >= 2 && month <= 4 && tmax >= 3 && tmin > -8) r.push(`оттепель до ${deg(tmax)}: тает снег, топит дворы и ливнёвку`);
  return { bad: r.length > 0, r, tmin, tmax };
}

module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");
  const q = req.query || {}, auth = String(req.headers.authorization || "");
  const okCron = process.env.CRON_SECRET && eq(auth, "Bearer " + process.env.CRON_SECRET);
  const okKey = process.env.STATS_PASSWORD && q.key && eq(q.key, process.env.STATS_PASSWORD);
  // без CRON_SECRET: принимаем только запуск по расписанию Vercel и не чаще раза в день, чтобы посторонний не мог слать сообщения
  let okDay = false;
  if (!okCron && !okKey && !process.env.CRON_SECRET && /^vercel-cron/i.test(String(req.headers["user-agent"] || ""))) {
    const k = await L.redis([["SET", "cron:" + L.day(0), 1, "NX", "EX", 172800]]);
    okDay = Boolean(k && k[0] === "OK");
  }
  if (!okCron && !okKey && !okDay) { res.status(401).end(); return; }
  let w;
  try {
    const u = `https://api.open-meteo.com/v1/forecast?latitude=${LAT}&longitude=${LON}&timezone=Asia%2FAlmaty&forecast_days=1&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,snowfall_sum`;
    w = await fetch(u).then((r) => r.json());
    if (!w || !w.daily) throw new Error("no data");
  } catch (e) { res.status(502).json({ error: "weather" }); return; }
  const today = L.day(0), j = judge(w, 0);
  await L.redis([["SET", "w:" + today, JSON.stringify({ bad: j.bad, r: j.r, tmin: j.tmin, tmax: j.tmax }), "EX", 60 * 60 * 24 * 400]]);

  // своя статистика: обращения в непогоду и в обычные дни за последние 120 дней
  let stat = "";
  const ds = []; for (let i = 1; i <= 120; i++) ds.push(L.day(i));
  const r = await L.redis(ds.flatMap((d) => [["GET", "w:" + d], ["HMGET", "d:" + d, "call", "wa"]]));
  if (r) {
    const bad = [], norm = [];
    for (let i = 0; i < ds.length; i++) {
      const wd = r[i * 2]; if (!wd) continue;
      let o = {}; try { o = JSON.parse(wd); } catch (e) { continue; }
      const x = r[i * 2 + 1] || [], n = (+x[0] || 0) + (+x[1] || 0);
      (o.bad ? bad : norm).push(n);
    }
    const avg = (a) => a.reduce((s, v) => s + v, 0) / a.length;
    if (bad.length >= 3 && norm.length >= 5 && avg(norm) > 0) {
      const k = avg(bad) / avg(norm);
      if (k >= 1.2) stat = `По статистике вашего сайта в такие дни обращений в среднем в ${k.toFixed(1).replace(".", ",")} раза больше.`;
    }
  }
  const out = { day: today, bad: j.bad, reasons: j.r, tmin: j.tmin, tmax: j.tmax, sent: 0 };
  if (j.bad || (q.force && okKey)) {
    const text = j.bad
      ? [`<b>Непогода сегодня: ${CITY}</b>`, "", ...j.r.map((x) => x[0].toUpperCase() + x.slice(1)), "",
         stat || "В такую погоду засоров и вызовов обычно больше.",
         "Совет: с утра поднимите дневной бюджет Google Рекламы и держите телефон под рукой."].join("\n")
      : `<b>Погода сегодня: ${CITY}</b>\n\nОт ${deg(j.tmin)} до ${deg(j.tmax)}, без опасных явлений. Это проверочное сообщение.`;
    const list = await L.chats();
    for (const c of list) { const x = await L.tg("sendMessage", { chat_id: c, text, parse_mode: "HTML" }); if (x && x.ok) out.sent++; }
  }
  res.status(200).json(out);
};
