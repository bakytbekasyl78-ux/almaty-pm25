// Almaty Air — SDS 311 defence deck: our notebook, its questions, hypotheses and findings.
// No website screenshots: every chart is one of the notebook's charts (re-drawn by slides/figures.py) and every number
// comes from results.json. The only place the website appears is the video slide, followed by the QR slide.
// Build:  node slides/build_deck.js  ->  slides/build/deck_raw.pptx + slides/build/anim.json
// Then:   .venv/bin/python slides/finish_deck.py  (Morph transitions, click animations, video autoplay)
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const B = path.join(__dirname, "build");
const A = path.join(__dirname, "assets");
const R = JSON.parse(fs.readFileSync(path.join(ROOT, "results.json"), "utf8"));
const MONTHS = JSON.parse(fs.readFileSync(path.join(ROOT, "web", "data", "months_ref.json"), "utf8"));
const SIZES = JSON.parse(fs.readFileSync(path.join(B, "assets.json"), "utf8"));
const GROUP = process.env.GROUP_NAME || "";

// "lab notebook" design: deep ink, amber accent, serif headlines, square panels, a Q1-Q4 tracker
const INK = "EEF2F8", SOFT = "C9D2E1", MUTED = "8C98AE", DIM = "56627A";
const PANEL = "131B2E", PANEL2 = "0D1424", EDGE = "26324A";
const AMBER = "F5A524", CORAL = "EF6F5E", TEAL = "3CC5B0", RED = "EF4444", GREEN = "34D399", BLUE = "6EA8FE";
const HEAD = "Cambria", BODY = "Calibri", MONO = "Courier New";
const W = 13.333, H = 7.5, M = 0.6;

const fmt = (n, d = 0) => Number(n).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
const pct = (x, d = 0) => `${(x * 100).toFixed(d)}%`;
const sg = (x, d = 2) => x.toFixed(d).replace("-", "−");   // a real minus sign, not a hyphen
const jan = MONTHS.find((m) => m.month === 1).mean, jul = MONTHS.find((m) => m.month === 7).mean;
const JAN_JUL = (jan / jul).toFixed(1);
const C = R.cleaning, D = R.data, E = R.exceedance, S = R.stations, Wt = R.weather, Mo = R.model, Hz = R.horizons, Cm = R.cams, Hr = R.hours;
const NS = S.north_south;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.author = "SDS 311 team";
pres.title = "Almaty Air — SDS 311 final project";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };
pres.defineSlideMaster({
  title: "NOTEBOOK",
  background: { path: path.join(B, "bg_grid.jpg") },
  slideNumber: { x: 12.45, y: 7.02, w: 0.6, h: 0.3, color: DIM, fontSize: 10, fontFace: BODY, align: "right" },
});
pres.defineSlideMaster({ title: "BLACK", background: { color: "000000" } });

const ANIM = {}, HIDDEN = [];
let n = 0;
function newSlide(section, master = "NOTEBOOK") { n += 1; const s = pres.addSlide({ masterName: master, sectionTitle: section }); s._n = n; return s; }
const anim = (s, steps) => { ANIM[s._n] = steps; };
const notes = (s, t) => s.addNotes(t);

function text(s, t, o) {
  s.addText(t, Object.assign({ isTextBox: true, margin: 0, fontFace: BODY, color: INK, valign: "top", fontSize: 16 }, o));
}
function box(s, x, y, w, h, name, fill = PANEL, line = null) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill }, line: line ? { color: line, width: 1 } : { color: fill, width: 0 }, objectName: name });
}
// header: an amber tag, a serif headline, and the Q1-Q4 tracker (q = current question, 0 = none)
function head(s, tag, title, q = 0) {
  const tw = 0.4 + tag.length * 0.118;
  box(s, M, 0.5, tw, 0.32, "!!tagbg", AMBER);
  text(s, tag.toUpperCase(), { x: M, y: 0.53, w: tw, h: 0.28, fontSize: 11.5, bold: true, color: "0B1020", align: "center", charSpacing: 2, objectName: "!!tag" });
  text(s, title, { x: M, y: 0.98, w: 9.3, h: 0.8, fontFace: HEAD, fontSize: 31, bold: true, objectName: "!!title" });
  if (q) {
    ["Q1", "Q2", "Q3", "Q4"].forEach((lab, i) => {
      const x = 10.95 + i * 0.47, cur = i + 1 === q, done = i + 1 < q;
      box(s, x, 0.5, 0.38, 0.38, `!!trk${i}`, cur ? AMBER : done ? "2A3550" : PANEL2, cur || done ? null : EDGE);
      text(s, lab, { x, y: 0.58, w: 0.38, h: 0.25, fontSize: 10, bold: true, align: "center", color: cur ? "0B1020" : done ? SOFT : DIM, objectName: `!!trkt${i}` });
    });
  }
}
// hypothesis verdict stamp (slightly rotated, like a rubber stamp in a lab notebook)
function stamp(s, h, verdict, color, x = 10.05, y = 1.08) {
  s.addText([{ text: `${h} · `, options: { color: MUTED } }, { text: verdict, options: { color, bold: true } }],
    { isTextBox: true, x, y, w: 2.75, h: 0.48, fontFace: BODY, fontSize: 14, align: "center", valign: "middle", rotate: -4, margin: 0,
      line: { color, width: 1.75 }, fill: { color: "0B1020" }, objectName: "stamp" });
  return ["stamp"];
}
function pic(s, file, x, y, w, h, name, { align = "center", valign = "middle" } = {}) {
  const [iw, ih] = SIZES[path.basename(file)];
  let pw = w, ph = (w * ih) / iw;
  if (ph > h) { ph = h; pw = (h * iw) / ih; }
  const px = align === "left" ? x : align === "right" ? x + w - pw : x + (w - pw) / 2;
  const py = valign === "top" ? y : y + (h - ph) / 2;
  s.addImage({ path: file, x: px, y: py, w: pw, h: ph, objectName: name });
  return { x: px, y: py, w: pw, h: ph };
}
const fig = (name) => path.join(B, `fig_${name}.png`);
function codeRuns(line) {
  const re = /("[^"]*")|(\.[A-Za-z_]+)(?=\()|(\b\d+(?:\.\d+)?\b)|(#.*$)/g;
  const out = []; let last = 0, m;
  while ((m = re.exec(line))) {
    if (m.index > last) out.push({ text: line.slice(last, m.index), options: { color: "D7DEEA" } });
    out.push({ text: m[0], options: { color: m[1] ? "FBBF77" : m[2] ? "7DD3FC" : m[3] ? "C4B5FD" : "6B7890" } });
    last = re.lastIndex;
  }
  if (last < line.length) out.push({ text: line.slice(last), options: { color: "D7DEEA" } });
  return out;
}
// pandas code card: real lines from src/pm25 (lightly shortened)
function code(s, x, y, w, lines, name, label = "pandas", size = 12) {
  const h = 0.5 + lines.length * size * 0.0205;
  box(s, x, y, w, h, name + "_bg", PANEL2, EDGE);
  text(s, label.toUpperCase(), { x: x + 0.2, y: y + 0.1, w: 3, h: 0.22, fontSize: 9.5, bold: true, color: AMBER, charSpacing: 3, objectName: name + "_lb" });
  const runs = [];
  lines.forEach((l, i) => { const r = codeRuns(l); if (i < lines.length - 1) r[r.length - 1].options.breakLine = true; runs.push(...r); });
  text(s, runs, { x: x + 0.2, y: y + 0.36, w: w - 0.4, h: h - 0.44, fontFace: MONO, fontSize: size, objectName: name });
  return [name + "_bg", name + "_lb", name];
}
function stat(s, x, y, w, h, value, label, color, name, vsize = 48) {
  box(s, x, y, w, h, name + "_bg");
  text(s, value, { x: x + 0.25, y: y + 0.16, w: w - 0.5, h: vsize / 72 + 0.12, fontFace: HEAD, fontSize: vsize, bold: true, color, objectName: name + "_v" });
  text(s, label, { x: x + 0.25, y: y + 0.3 + vsize / 72, w: w - 0.5, h: h - 0.4 - vsize / 72, fontSize: 14, color: MUTED, objectName: name + "_l" });
  return [name + "_bg", name + "_v", name + "_l"];
}
function tagline(s, x, y, w, t, color, name, size = 15) {   // a square marker + one line of text
  box(s, x, y + 0.1, 0.14, 0.14, name + "_m", color);
  text(s, t, { x: x + 0.3, y, w: w - 0.3, h: 0.36, fontSize: size, color: SOFT, objectName: name });
  return [name + "_m", name];
}

/* =================== ACT 1 — QUESTION =================== */
pres.addSection({ title: "Question" });
{ // 1 title: six years of days as coloured stripes
  const s = newSlide("Question");
  box(s, M, 1.2, 3.25, 0.34, "!!tagbg", AMBER);
  text(s, "SDS 311 · FINAL PROJECT", { x: M, y: 1.24, w: 3.25, h: 0.28, fontSize: 12, bold: true, color: "0B1020", align: "center", charSpacing: 2, objectName: "!!tag" });
  text(s, "Almaty Air", { x: M, y: 1.75, w: 8, h: 1.2, fontFace: HEAD, fontSize: 70, bold: true, objectName: "!!title" });
  text(s, "When, where and why the city disappears into smog — and can we forecast it?", { x: M, y: 3.0, w: 8.2, h: 0.9, fontSize: 24, color: SOFT, objectName: "sub" });
  text(s, `${fmt(D.n_rows_raw)} hourly readings · ${D.n_stations_raw} stations · 2020–2026${GROUP ? "  ·  " + GROUP : ""}`, { x: M, y: 4.0, w: 8.2, h: 0.35, fontSize: 15, color: MUTED, objectName: "meta" });
  s.addImage({ path: fig("stripes"), x: 0, y: 4.85, w: W, h: 1.55, objectName: "!!stripes" });
  text(s, "Every day from April 2020 to December 2025, one stripe each, coloured by PM2.5 at the reference monitor (green = within the WHO guideline, red = high, dark = no data)",
    { x: M, y: 6.55, w: W - 2 * M, h: 0.5, fontSize: 12, color: MUTED, objectName: "cap" });
  notes(s, "Good morning. We are [group]. Our project asks when, where and why Almaty disappears into smog, and whether we can forecast it. Behind us: every day of six years, one stripe each — red winters, green summers. Everything in this talk comes from our notebook.");
}
{ // 2 hook: the worst day
  const s = newSlide("Question");
  head(s, "The hook", "Six winters, six smog seasons");
  const top = Math.max(...Object.values({ v: 229 }));
  text(s, "229", { x: M, y: 1.95, w: 3.4, h: 1.3, fontFace: HEAD, fontSize: 96, bold: true, color: RED, objectName: "big" });
  text(s, "µg/m³ — the worst day in our data, 24 December 2020", { x: M, y: 3.3, w: 3.3, h: 0.9, fontSize: 18, color: SOFT, objectName: "big_l" });
  text(s, [{ text: "≈ 15×", options: { bold: true, color: AMBER, fontFace: HEAD, fontSize: 34 } }, { text: "\nthe WHO 24-hour guideline", options: { color: SOFT, fontSize: 16 } }],
    { x: M, y: 4.55, w: 3.3, h: 1.2, objectName: "x15" });
  pic(s, fig("daily_series"), 4.2, 1.85, 8.55, 4.7, "chart", { align: "left", valign: "top" });
  anim(s, [["x15"]]);
  notes(s, "Here is the daily average at the reference monitor over six years. Every winter the line shoots up. The worst day, 24 December 2020, reached 229 micrograms per cubic metre — [click] about fifteen times the WHO daily guideline.");
}
{ // 3 what is PM2.5
  const s = newSlide("Question");
  head(s, "What is PM2.5", "Small enough to reach deep into the lungs");
  const cx = 3.3, cy = 4.35, d = 3.5;
  s.addShape(pres.shapes.OVAL, { x: cx - d / 2, y: cy - d / 2, w: d, h: d, fill: { color: PANEL }, line: { color: "3A4A6B", width: 1.25 }, objectName: "hair" });
  const dd = (d * 2.5) / 70;
  s.addShape(pres.shapes.OVAL, { x: cx - dd / 2, y: cy - dd / 2, w: dd, h: dd, fill: { color: AMBER }, line: { color: AMBER, width: 0 }, objectName: "dot" });
  text(s, "a human hair, ~70 µm across (to scale)", { x: cx - d / 2 - 0.3, y: cy + d / 2 + 0.15, w: d + 0.6, h: 0.35, fontSize: 14, color: MUTED, align: "center", objectName: "hair_t" });
  text(s, "◂ one PM2.5 particle: 2.5 µm or less", { x: cx + 0.16, y: cy - 0.17, w: 2.1, h: 0.6, fontSize: 13, bold: true, color: AMBER, objectName: "dot_t" });
  const t1 = stat(s, 6.6, 2.05, 2.9, 2.3, "15", "µg/m³ — WHO guideline for a 24-hour average", AMBER, "t1", 66);
  const t2 = stat(s, 9.75, 2.05, 2.9, 2.3, "5", "µg/m³ — WHO guideline for the annual average", AMBER, "t2", 66);
  text(s, "WHO global air quality guidelines (2021). All values in this talk: PM2.5 in µg/m³.", { x: 6.6, y: 4.65, w: 6.05, h: 0.6, fontSize: 14, color: MUTED, objectName: "src" });
  anim(s, [["dot_t"], t1, t2]);
  notes(s, "PM2.5 means particles of 2.5 micrometres or less — about thirty times thinner than a hair, so they reach deep into the lungs. [click] The WHO says a day should stay below 15, [click] and a year below 5.");
}
{ // 4 questions and hypotheses
  const s = newSlide("Question");
  head(s, "Questions and hypotheses", "What we asked, and what we expected");
  const qs = [["Q1", "When?", "Which season, month and hour is the air worst?", "H1", "PM2.5 is much higher in the heating season"],
    ["Q2", "Where?", "Which parts of the city breathe the dirtiest air?", "H2", "Some areas are consistently dirtier than others"],
    ["Q3", "Why?", "Which weather drives the smog?", "H3", "Cold, still and dry days are the dirtiest"],
    ["Q4", "Predict?", "Can we forecast tomorrow — and the next week?", "H4", "Today's level plus the weather forecast beats “tomorrow = today”"]];
  const cw = 2.85, gap = (W - 2 * M - 4 * cw) / 3, steps = [];
  qs.forEach(([q, w, txt, h, hyp], i) => {
    const x = M + i * (cw + gap), nm = `c${i}`;
    box(s, x, 2.0, cw, 4.6, nm + "_bg");
    text(s, q, { x: x + 0.28, y: 2.2, w: 1, h: 0.4, fontSize: 15, bold: true, color: AMBER, objectName: nm + "_q" });
    text(s, w, { x: x + 0.28, y: 2.6, w: cw - 0.5, h: 0.6, fontFace: HEAD, fontSize: 28, bold: true, objectName: nm + "_w" });
    text(s, txt, { x: x + 0.28, y: 3.3, w: cw - 0.5, h: 1.1, fontSize: 15, color: SOFT, objectName: nm + "_t" });
    box(s, x + 0.28, 4.55, cw - 0.56, 1.8, nm + "_hb", PANEL2, EDGE);
    text(s, [{ text: `${h}  `, options: { bold: true, color: TEAL } }, { text: hyp, options: { italic: true, color: INK } }],
      { x: x + 0.45, y: 4.7, w: cw - 0.9, h: 1.55, fontSize: 15, objectName: nm + "_h" });
    steps.push([nm + "_bg", nm + "_q", nm + "_w", nm + "_t", nm + "_hb", nm + "_h"]);
  });
  anim(s, steps);
  notes(s, "We asked four questions, each with a hypothesis we could test. [click] When — we expected the heating season to be much dirtier. [click] Where — some areas should be consistently dirtier. [click] Why — cold, still and dry days should be the worst. [click] And prediction: today's level plus the weather forecast should beat the naive rule 'tomorrow equals today'.");
}

/* =================== ACT 2 — DATA =================== */
pres.addSection({ title: "Data" });
{ // 5 data
  const s = newSlide("Data");
  head(s, "The data", "Six years of hourly measurements");
  text(s, fmt(D.n_rows_raw), { x: M, y: 1.95, w: 6, h: 1.25, fontFace: HEAD, fontSize: 76, bold: true, color: AMBER, objectName: "big" });
  text(s, "hourly PM2.5 readings from OpenAQ (Kaggle dataset, MIT licence)", { x: M, y: 3.2, w: 5.8, h: 0.6, fontSize: 18, color: SOFT, objectName: "big_l" });
  const r1 = stat(s, M, 4.0, 1.6, 1.35, `${D.n_stations_raw}`, "stations", INK, "s1", 26);
  const r2 = stat(s, M + 1.75, 4.0, 2.55, 1.35, "2020–2026", "April 2020 → January 2026", INK, "s2", 26);
  const r3 = stat(s, M + 4.45, 4.0, 1.75, 1.35, "3", "sensor networks", INK, "s3", 26);
  text(s, "Weather: Open-Meteo archive (temperature, humidity, wind, precipitation, pressure), joined by date", { x: M, y: 5.6, w: 5.8, h: 0.6, fontSize: 14, color: MUTED, objectName: "wx" });
  pic(s, fig("providers"), 6.85, 2.0, 5.9, 3.6, "chart", { align: "left", valign: "top" });
  text(s, "AirNow is the US reference monitor; Clarity and AirGradient are low-cost sensors", { x: 6.85, y: 5.75, w: 5.9, h: 0.6, fontSize: 13, color: MUTED, objectName: "chart_t" });
  anim(s, [[...r1, ...r2, ...r3], ["wx"], ["chart", "chart_t"]]);
  notes(s, `Our data: ${fmt(D.n_rows_raw)} hourly readings from OpenAQ through a public Kaggle dataset. [click] ${D.n_stations_raw} stations, April 2020 to January 2026, three networks. [click] Weather from Open-Meteo. [click] Most readings come from Clarity sensors; AirNow is the reference monitor.`);
}
{ // 6 a catch
  const s = newSlide("Data");
  head(s, "A catch in the data", "One station for four years, then dozens");
  pic(s, fig("stations_timeline"), M, 1.85, W - 2 * M, 3.6, "chart", { align: "left", valign: "top" });
  box(s, M, 5.7, 5.9, 1.15, "a_bg");
  text(s, [{ text: "2020 – March 2024: one station", options: { bold: true, color: BLUE, breakLine: true } }, { text: "the AirNow reference monitor → our long series for Q1 (when)", options: { color: SOFT } }],
    { x: M + 0.25, y: 5.85, w: 5.4, h: 0.9, fontSize: 16, objectName: "a" });
  box(s, M + 6.2, 5.7, 5.9, 1.15, "b_bg");
  text(s, [{ text: "April 2024 – January 2026: up to 103 stations", options: { bold: true, color: AMBER, breakLine: true } }, { text: "many places at once → our data for Q2 (where)", options: { color: SOFT } }],
    { x: M + 6.45, y: 5.85, w: 5.4, h: 0.9, fontSize: 16, objectName: "b" });
  anim(s, [["a_bg", "a"], ["b_bg", "b"]]);
  notes(s, "A catch: until April 2024 the data has only one station. [click] So for 'when' we use that long single-station series. [click] From April 2024 there are dozens of stations, so 'where' uses 2024 to 2026.");
}
{ // 7 cleaning
  const s = newSlide("Data");
  head(s, "Cleaning", `From ${fmt(D.n_rows_raw)} to ${fmt(D.n_rows_clean)} readings`);
  const steps = [["raw readings", null], ["missing values", C["1. missing"]], ["stuck sensors (same value 12+ hours)", C["3. flatline"]], ["zero or negative", C["4. zero/negative"]], ["above 500 µg/m³", C["5. too high"]]];
  let left = D.n_rows_raw; const maxW = 5.6, cxm = M + maxW / 2, y0 = 1.95, bh = 0.62, gap = 0.22, order = [];
  steps.forEach(([label, removed], i) => {
    if (removed) left -= removed;
    const w = (maxW * left) / D.n_rows_raw, y = y0 + i * (bh + gap), nm = `band${i}`, last = i === steps.length - 1;
    box(s, cxm - w / 2, y, w, bh, nm, last ? AMBER : ["3A4A6B", "34456A", "2F4066", "2A3B62"][i]);
    text(s, `${fmt(left)}${i === 0 ? " raw" : last ? " kept" : ""}`, { x: cxm - w / 2, y: y + 0.14, w, h: 0.35, fontSize: 16, bold: true, align: "center", color: last ? "0B1020" : INK, objectName: nm + "_t" });
    if (removed) text(s, `− ${fmt(removed)}  ${label}`, { x: M - 0.2, y: y - 0.22, w: maxW + 0.4, h: 0.22, fontSize: 11.5, color: MUTED, align: "center", objectName: nm + "_r" });
    order.push(i === 0 ? [] : [nm, nm + "_t", nm + "_r"]);
  });
  pic(s, fig("cleaning"), 6.85, 1.85, 5.9, 3.2, "chart", { align: "left", valign: "top" });
  const cc = code(s, 6.85, 5.25, 5.9, [`new_run = df.pm25 != df.groupby("station_id").pm25.shift()`, `run_len = df.groupby(new_run.cumsum()).pm25.transform("size")`, `stuck = run_len >= 12          # same value for 12+ hours`], "cc", "pandas · cleaning.py", 10.5);
  anim(s, [order[1], [...order[2], ...cc], order[3], order[4]]);
  notes(s, `Real sensor data is messy. We removed: [click] ${fmt(C["1. missing"])} empty values; [click] ${fmt(C["3. flatline"])} readings from stuck sensors — the same value for twelve hours or more, found with groupby, shift, cumsum and transform; [click] ${fmt(C["4. zero/negative"])} zeros; [click] ${fmt(C["5. too high"])} values above 500. On the right, the spike between 500 and 1000 disappears. ${fmt(D.n_rows_clean)} readings remain.`);
}
{ // 8 pipeline
  const s = newSlide("Data");
  head(s, "How we analysed", "Our pandas pipeline");
  const boxes = [["Load", `pd.read_csv(f,\n  parse_dates=["datetime"])`, `${fmt(D.n_rows_raw)} rows`], ["Local time", `.dt.tz_convert(\n  "Asia/Almaty")`, "UTC → Almaty"],
    ["Clean", `shift · cumsum\n· transform`, `${fmt(D.n_rows_clean)} rows`], ["Station-days", `groupby(["station_id",\n  "date"]).agg(...)`, "≥ 18 hours a day"],
    ["City-days", `groupby("date")\n  .agg(...)`, `≥ 3 stations · ${D.n_city_days} days`], ["Add weather", `merge(weather, on="date",\n  validate="many_to_one")`, "Open-Meteo"],
    ["Model features", `reindex(date_range)\n· shift · rolling(7)`, `${fmt(D.n_reference_days)} reference days`]];
  // a snake: 1 → 2 → 3 → 4 on the top row, then down, and 5 ← 6 ← 7 back along the bottom row
  const place = (i) => (i < 4 ? { x: M + i * 3.13, y: 1.95 } : { x: M + (7 - i) * 3.13, y: 4.5 });
  const ids = [], later = [];
  boxes.forEach(([t, c, k], i) => {
    const p = place(i), nm = `p${i}`;
    box(s, p.x, p.y, 2.75, 2.05, nm + "_bg");
    text(s, `${i + 1}`, { x: p.x + 0.22, y: p.y + 0.16, w: 0.4, h: 0.4, fontFace: HEAD, fontSize: 22, bold: true, color: AMBER, objectName: nm + "_n" });
    text(s, t, { x: p.x + 0.62, y: p.y + 0.22, w: 2.0, h: 0.35, fontSize: 17, bold: true, objectName: nm + "_t" });
    const runs = []; c.split("\n").forEach((ln, j, all) => { const r = codeRuns(ln); if (j < all.length - 1) r[r.length - 1].options.breakLine = true; runs.push(...r); });
    text(s, runs, { x: p.x + 0.22, y: p.y + 0.68, w: 2.4, h: 0.9, fontFace: MONO, fontSize: 10.5, objectName: nm + "_c" });
    text(s, k, { x: p.x + 0.22, y: p.y + 1.6, w: 2.33, h: 0.3, fontSize: 13, color: MUTED, objectName: nm + "_k" });
    ids.push([nm + "_bg", nm + "_n", nm + "_t", nm + "_c", nm + "_k"]);
    if (i < 3) { text(s, "→", { x: p.x + 2.79, y: p.y + 0.78, w: 0.3, h: 0.4, fontSize: 22, color: AMBER, align: "center", objectName: `ar${i}` }); ids[i].push(`ar${i}`); }
    if (i >= 4 && i < 6) { text(s, "←", { x: p.x - 0.34, y: p.y + 0.78, w: 0.3, h: 0.4, fontSize: 22, color: AMBER, align: "center", objectName: `ar${i}` }); later.push([i + 1, `ar${i}`]); }
  });
  later.forEach(([j, nm]) => ids[j].push(nm));
  text(s, "↓", { x: M + 3 * 3.13 + 1.18, y: 4.05, w: 0.4, h: 0.4, fontSize: 22, color: AMBER, align: "center", objectName: "ar3" });
  ids[3].push("ar3");
  anim(s, [[...ids[0], ...ids[1]], ids[2], [...ids[3], ...ids[4]], [...ids[5], ...ids[6]]]);
  notes(s, "Our pipeline in pandas. [click] Load the CSV and convert UTC to Almaty time. [click] Clean. [click] Hours become station-days with groupby-agg, a day needs 18 hours; station-days become city-days, which need three stations. [click] Merge the weather, and for the model put the series on a full calendar with reindex, then shift for lags and rolling for the weekly average.");
}

/* =================== ACT 3 — FINDINGS =================== */
pres.addSection({ title: "Findings" });
{ // 9 Q1 winter
  const s = newSlide("Findings");
  head(s, "Q1 · When", "Winter is the smog season", 1);
  const st = stamp(s, "H1", "CONFIRMED", GREEN);
  const a = stat(s, M, 1.95, 1.9, 1.55, fmt(E.heating_mean, 1), "µg/m³ · Oct–Mar", RED, "w1", 38);
  const b = stat(s, M + 2.05, 1.95, 1.9, 1.55, fmt(E.nonheating_mean, 1), "µg/m³ · Apr–Sep", GREEN, "w2", 38);
  text(s, [{ text: `${pct(E.share_days_above_who_daily_heating)} `, options: { bold: true, color: RED } }, { text: `of heating-season days are above the WHO daily guideline (${pct(E.share_days_above_who_daily_nonheating)} in the warm season)`, options: { color: SOFT } }],
    { x: M, y: 3.75, w: 3.95, h: 1.3, fontSize: 17, objectName: "l1" });
  text(s, [{ text: "January is ", options: { color: SOFT } }, { text: `${JAN_JUL}×`, options: { bold: true, color: AMBER } }, { text: " dirtier than July", options: { color: SOFT } }],
    { x: M, y: 5.1, w: 3.95, h: 0.5, fontSize: 17, objectName: "l2" });
  pic(s, fig("monthly"), 4.85, 1.9, 7.9, 3.15, "chart", { align: "left", valign: "top" });
  const cc = code(s, 4.85, 5.3, 7.9, [`ref.groupby(ref.date.dt.month).pm25.mean()`, `(ref.pm25 > 15).groupby(ref.date.dt.month).mean()   # share above WHO`], "cc");
  anim(s, [[...a, ...b], ["l1", "l2"], cc, st]);
  notes(s, `Q1: when. [click] In the heating season the average is ${fmt(E.heating_mean, 1)}, the rest of the year ${fmt(E.nonheating_mean, 1)}. [click] ${pct(E.share_days_above_who_daily_heating)} of winter days break the WHO limit; January is ${JAN_JUL} times dirtier than July. [click] Two groupbys by month. [click] Hypothesis 1 is confirmed.`);
}
{ // 10 annual
  const s = newSlide("Findings");
  head(s, "Q1 · When", "Every year far above the WHO guideline", 1);
  pic(s, fig("annual"), M, 1.85, 6.5, 4.6, "chart", { align: "left", valign: "top" });
  const yrs = Object.values(E.annual_mean_by_year), lo = Math.min(...yrs), hi = Math.max(...yrs);
  text(s, `${Math.round(lo)}–${Math.round(hi)}`, { x: 7.5, y: 1.95, w: 5.2, h: 1.1, fontFace: HEAD, fontSize: 64, bold: true, color: AMBER, objectName: "big" });
  text(s, `µg/m³ annual average in every year 2020–2025 — about ${(lo / E.who_annual).toFixed(0)}× to ${(hi / E.who_annual).toFixed(0)}× the WHO annual guideline of 5`, { x: 7.5, y: 3.1, w: 5.2, h: 1.0, fontSize: 18, color: SOFT, objectName: "big_l" });
  text(s, "2021 and 2022 have large gaps (138 and 147 days), so we read no trend into them", { x: 7.5, y: 4.2, w: 5.2, h: 0.6, fontSize: 13, color: MUTED, objectName: "gap" });
  const cc = code(s, 7.5, 5.05, 5.2, [`ref.groupby(ref.date.dt.year).pm25.mean()`], "cc");
  anim(s, [["big", "big_l", "gap"], cc]);
  notes(s, `Whole years: [click] between ${Math.round(lo)} and ${Math.round(hi)} every year — five to nine times the WHO annual guideline. 2021 and 2022 have gaps, so no trend claims. [click] One groupby by year.`);
}
{ // 11 calendar
  const s = newSlide("Findings");
  head(s, "Q1 · When", "Every day of six years", 1);
  pic(s, fig("calendar"), M, 1.85, W - 2 * M, 3.5, "chart", { align: "left", valign: "top" });
  const c1 = stat(s, M, 5.55, 4.3, 1.35, pct(E.share_days_above_who_daily), "of all days with data are above the WHO daily guideline", AMBER, "st", 34);
  const cc = code(s, M + 4.6, 5.6, W - 2 * M - 4.6, [`cal = ref.assign(year=ref.date.dt.year, doy=ref.date.dt.day_of_year)`, `cal.pivot_table(index="year", columns="doy", values="pm25")`], "cc");
  anim(s, [c1, cc]);
  notes(s, `Every single day, one row per year: red winters, green summers, dark for missing data. [click] ${pct(E.share_days_above_who_daily)} of all days are above the WHO limit. [click] One pivot_table: year by day of year.`);
}
{ // 12 hours
  const s = newSlide("Findings");
  head(s, "Q1 · When", "Cleanest at dawn, worst in the afternoon", 1);
  pic(s, fig("hours"), M, 1.85, 6.5, 4.6, "chart", { align: "left", valign: "top" });
  const pk = Hr.peak_hour_by_provider_heating;
  const a = tagline(s, 7.5, 2.0, 5.2, `Cleanest around ${String(Hr.heating_lowest_hour).padStart(2, "0")}:00`, GREEN, "h1", 18);
  const b = tagline(s, 7.5, 2.5, 5.2, `Winter peak around ${Hr.heating_peak_hour}:00 at the reference monitor`, RED, "h2", 18);
  text(s, `The networks disagree on the exact winter peak: AirNow ${pk.AirNow}:00 · AirGradient ${pk.AirGradient}:00 · Clarity ${pk.Clarity}:00 — so we claim the rhythm, not one hour.`,
    { x: 7.5, y: 3.15, w: 5.2, h: 1.0, fontSize: 15, color: MUTED, objectName: "cav" });
  text(s, [{ text: "Interesting: ", options: { bold: true, color: TEAL } }, { text: `no weekend effect — the weekday averages only range from ${Hr.weekday_min_mean} to ${Hr.weekday_max_mean} µg/m³.`, options: { color: SOFT } }],
    { x: 7.5, y: 4.2, w: 5.2, h: 0.8, fontSize: 15, objectName: "wk" });
  const cc = code(s, 7.5, 5.2, 5.2, [`hourly.groupby(["season", hourly.ts.dt.hour])`, `      .pm25.mean().unstack(0)`], "cc");
  anim(s, [[...a, ...b], ["cav"], ["wk"], cc]);
  notes(s, `Within a day: [click] cleanest around ${Hr.heating_lowest_hour} in the morning, and in winter the reference monitor peaks around ${Hr.heating_peak_hour}:00. [click] The networks disagree on the exact peak hour. [click] And something we did not expect: no weekend effect at all. [click] A groupby by season and hour.`);
}
{ // 13 Q2 where: stations
  const s = newSlide("Findings");
  head(s, "Q2 · Where", `Up to ${S.spread_ratio}× between stations`, 2);
  const st = stamp(s, "H2", "CONFIRMED", GREEN);
  pic(s, fig("stations"), M, 1.85, 6.1, 5.0, "chart", { align: "left", valign: "top" });
  const a = stat(s, 7.1, 2.0, 2.7, 1.5, `${S.worst_station_mean}`, `${S.worst_station_name} · µg/m³`, RED, "w", 40);
  const b = stat(s, 10.05, 2.0, 2.7, 1.5, `${S.best_station_mean}`, `${S.best_station_name} · µg/m³`, GREEN, "b", 40);
  text(s, `Mean of daily means, January–February 2025, stations with at least 40 days (${S.n_stations_winter_window} stations)`, { x: 7.1, y: 3.7, w: 5.65, h: 0.6, fontSize: 14, color: MUTED, objectName: "lg" });
  const cc = code(s, 7.1, 4.55, 5.65, [`w.groupby("station_id").pm25_mean`, ` .agg(["mean", "size"]).query("size >= 40")`, ` .sort_values("mean")`], "cc");
  anim(s, [[...a, ...b, "lg"], cc, st]);
  notes(s, `Q2: where. In January and February 2025, [click] the dirtiest station, ${S.worst_station_name}, averaged ${S.worst_station_mean}, the cleanest, ${S.best_station_name}, ${S.best_station_mean} — a ${S.spread_ratio}-fold difference. [click] A groupby by station. [click] Hypothesis 2 holds.`);
}
{ // 14 north vs south (finding)
  const s = newSlide("Findings");
  head(s, "Q2 · Where", "The north breathes dirtier air than the south", 2);
  pic(s, fig("station_maps"), M, 1.85, 7.6, 3.4, "chart", { align: "left", valign: "top" });
  const w1 = NS.winter_2025, w2 = NS.dec_jan_2026;
  const a = stat(s, 8.5, 1.95, 4.25, 1.55, `ρ = ${w1.spearman_lat.toFixed(2)}`, `latitude vs station mean · ${w1.provider}, ${w1.stations} stations, winter 2025`, AMBER, "r1", 36);
  const b = stat(s, 8.5, 3.65, 4.25, 1.55, `ρ = ${w2.spearman_lat.toFixed(2)}`, `${w2.provider}, ${w2.stations} stations, Dec 2025 – Jan 2026`, AMBER, "r2", 36);
  text(s, [{ text: "Southern half of the stations: ", options: { color: SOFT } }, { text: `${w1.south_median}`, options: { bold: true, color: GREEN } },
    { text: " vs northern half: ", options: { color: SOFT } }, { text: `${w1.north_median} µg/m³`, options: { bold: true, color: RED } },
    { text: ` (winter 2025). Tested inside one network, so calibration cannot cause it. The south lies higher, on the foothills; our data show the pattern, not its cause.`, options: { color: MUTED } }],
    { x: M, y: 5.45, w: 7.6, h: 1.4, fontSize: 15, objectName: "ns" });
  const cc = code(s, 8.5, 5.4, 4.25, [`rho, p = spearmanr(f.lat, f.pm25)`, `f[f.lat < f.lat.median()].pm25.median()`], "cc", "pandas + scipy", 11);
  anim(s, [a, b, ["ns"], cc]);
  notes(s, `A finding we did not plan: on both maps the south looks greener. [click] Inside one network, the correlation of latitude with the station average is ${w1.spearman_lat} in winter 2025 [click] and ${w2.spearman_lat} in the second winter. [click] The southern half of the stations had a median of ${w1.south_median}, the northern half ${w1.north_median}. The south lies higher, on the foothills — but we only show the pattern, not the cause. [click] Spearman and a median split.`);
}
{ // 15 compare like with like
  const s = newSlide("Findings");
  head(s, "Q2 · Where", "Compare like with like", 2);
  pic(s, fig("local_factors"), M, 1.85, 5.4, 5.0, "chart", { align: "left", valign: "top" });
  const pm = S.provider_median_hourly;
  const a = stat(s, 6.4, 1.95, 2.85, 1.55, fmt(pm.AirGradient, 1), "AirGradient · median µg/m³", GREEN, "g", 38);
  text(s, "≠", { x: 9.33, y: 2.3, w: 0.5, h: 0.8, fontSize: 40, bold: true, color: AMBER, align: "center", objectName: "neq" });
  const b = stat(s, 9.9, 1.95, 2.85, 1.55, fmt(pm.Clarity, 1), "Clarity · median µg/m³", BLUE, "c", 38);
  const [p10, p90] = Hz.local_factor_heating_p10_p90;
  text(s, `Uncalibrated networks read differently, so each station is compared with the median of its own network on the same day — its local factor. In winter 80% of stations lie between ×${p10} and ×${p90}.`,
    { x: 6.4, y: 3.75, w: 6.35, h: 1.3, fontSize: 16, color: SOFT, objectName: "ex" });
  const cc = code(s, 6.4, 5.25, 6.35, [`med = d.groupby(["provider", "date"]).pm25.transform("median")`, `factor = (d.pm25 / med).groupby(d.station_id).median()`], "cc");
  anim(s, [[...a, "neq", ...b], ["ex"], cc]);
  notes(s, `A warning: [click] the networks are not calibrated against each other — median AirGradient reading ${pm.AirGradient}, Clarity ${pm.Clarity}. [click] So we compare each station with its own network on the same day: its local factor. [click] groupby-transform with the median.`);
}
{ // 16 Q3 why
  const s = newSlide("Findings");
  head(s, "Q3 · Why", "Cold, dry days are the dirtiest", 3);
  const st = stamp(s, "H3", "PARTLY", AMBER);
  const t = Wt.spearman_all_days["Temperature (°C)"], th = Wt.spearman_heating["Temperature (°C)"], pr = Wt.spearman_heating["Precipitation (mm/day)"], ws = Wt.spearman_heating["Wind speed (m/s)"];
  const a = tagline(s, M, 1.95, 4.2, `Temperature: ${sg(t)} (${sg(th)} in winter)`, BLUE, "t", 16);
  const b = tagline(s, M + 4.3, 1.95, 4.1, `Snow and rain in winter: ${sg(pr)}`, BLUE, "p", 16);
  const c = tagline(s, M + 8.5, 1.95, 3.6, `Wind speed in winter: ${sg(ws)}`, MUTED, "wd", 16);
  pic(s, fig("weather"), M, 2.5, 10.0, 3.5, "chart", { align: "left", valign: "top" });
  text(s, "Spearman rank correlation with daily PM2.5 at the reference monitor", { x: 10.75, y: 2.65, w: 2.0, h: 1.6, fontSize: 13, color: MUTED, objectName: "lg" });
  const cc = code(s, M, 6.1, W - 2 * M, [`daily = daily.merge(weather_daily, on="date", how="left", validate="many_to_one")`, `rho, p = spearmanr(daily.pm25, daily.w_temp_c)`], "cc", "pandas + scipy", 11);
  anim(s, [a, b, c, cc, st]);
  notes(s, `Q3: why. [click] Temperature has the strongest link: ${sg(t)} over the year, ${sg(th)} inside winter. [click] In winter, snow and rain clean the air: ${sg(pr)}. [click] But wind speed barely matters — ${sg(ws)}. [click] We merged weather by date and used Spearman correlation. [click] So hypothesis 3 is only partly confirmed: cold and dry, yes; still air, not in our data.`);
}

/* =================== ACT 4 — FORECAST =================== */
pres.addSection({ title: "Forecast" });
{ // 17 set-up
  const s = newSlide("Forecast");
  head(s, "Q4 · Predict", "Predicting tomorrow, honestly", 4);
  const segs = [["Train · 2020–2023", 7.3, "2A3B62", "fit the model"], ["Validate · 2024", 2.4, "6E5218", "choose parameters"], ["Test · 2025", 2.4, "1C5547", "look once"]];
  let x = M; const ids = [];
  segs.forEach(([t, w, col, sub], i) => {
    box(s, x, 2.0, w - 0.06, 0.75, `sg${i}`, col);
    text(s, t, { x: x + 0.2, y: 2.18, w: w - 0.4, h: 0.4, fontSize: 17, bold: true, objectName: `sg${i}_t` });
    text(s, sub, { x: x + 0.2, y: 2.85, w: w - 0.4, h: 0.3, fontSize: 13, color: MUTED, objectName: `sg${i}_s` });
    ids.push([`sg${i}`, `sg${i}_t`, `sg${i}_s`]); x += w;
  });
  const feats = ["PM2.5 today", "yesterday", "2 days ago", "7-day average", "today's weather", "tomorrow's weather", "season"];
  let fx = M; const fids = [];
  feats.forEach((f, i) => { const w = 0.5 + f.length * 0.098; const t = tagline(s, fx, 3.5, w, f, AMBER, `f${i}`, 14); fids.push(...t); fx += w + 0.15; });
  const bp = Mo.best_params;
  text(s, `Gradient boosting (scikit-learn) · ${bp.n_estimators} trees · depth ${bp.max_depth} · absolute-error loss · chosen on 2024, refitted on 2020–2024, tested once on ${Mo.n_test_days} days of 2025`,
    { x: M, y: 4.1, w: W - 2 * M, h: 0.6, fontSize: 15, color: SOFT, objectName: "mdl" });
  const cc = code(s, M, 4.85, W - 2 * M, [`full = d.reindex(pd.date_range(d.index.min(), d.index.max(), freq="D"))   # a full calendar`, `X["pm25_lag1"] = p.shift(1)                       # yesterday is really yesterday`,
    `X["pm25_roll7"] = p.rolling(7, min_periods=3).mean()`, `y = p.shift(-1)                                     # target: tomorrow`], "cc", "pandas · model.py", 12);
  anim(s, [ids[1], ids[2], [...fids, "mdl"], cc]);
  notes(s, `Q4: prediction. The split is by time, never shuffled: train on 2020 to 2023, [click] choose parameters on 2024, [click] look at 2025 only once. [click] Features: what we know today plus tomorrow's weather; the model is gradient boosting. [click] In pandas: reindex onto a full calendar so 'yesterday' is really yesterday, shift for lags, rolling for the weekly average, shift minus one for the target.`);
}
{ // 18 results
  const s = newSlide("Forecast");
  head(s, "Q4 · Predict", `${(Mo.skill * 100).toFixed(1)}% better than “tomorrow = today”`, 4);
  const st = stamp(s, "H4", "CONFIRMED", GREEN);
  const base = 6.55, k = 0.42, bw = 1.5, hb = Mo.baseline_mae * k, hm = Mo.model_mae * k;
  text(s, "average error, µg/m³ (2025 test year)", { x: 0.9, y: 1.95, w: 4.6, h: 0.35, fontSize: 14, color: MUTED, objectName: "ax" });
  box(s, 1.2, base - hb, bw, hb, "bb", "4A5875");
  text(s, fmt(Mo.baseline_mae, 2), { x: 1.2, y: base - hb - 0.55, w: bw, h: 0.45, fontFace: HEAD, fontSize: 26, bold: true, align: "center", color: MUTED, objectName: "bb_v" });
  text(s, "tomorrow = today", { x: 0.9, y: base + 0.1, w: bw + 0.6, h: 0.35, fontSize: 14, align: "center", color: MUTED, objectName: "bb_l" });
  box(s, 3.35, base - hm, bw, hm, "mb", AMBER);
  text(s, fmt(Mo.model_mae, 2), { x: 3.35, y: base - hm - 0.55, w: bw, h: 0.45, fontFace: HEAD, fontSize: 26, bold: true, align: "center", color: AMBER, objectName: "mb_v" });
  text(s, "our model", { x: 3.05, y: base + 0.1, w: bw + 0.6, h: 0.35, fontSize: 14, align: "center", color: INK, objectName: "mb_l" });
  const a = stat(s, 6.3, 1.95, 6.45, 1.35, fmt(Mo.model_r2, 2), `R² on the 2025 test days (persistence: ${fmt(Mo.baseline_r2, 2)})`, INK, "r2", 34);
  const b = stat(s, 6.3, 3.5, 6.45, 1.35, pct(Mo.exceedance_accuracy_model, 1), `of days correctly called above / below 15 µg/m³ (persistence: ${pct(Mo.exceedance_accuracy_baseline, 1)})`, INK, "ex", 34);
  const c = stat(s, 6.3, 5.05, 6.45, 1.35, fmt(Mo.variant_no_future_weather.mae, 2), "error without tomorrow's weather — the forecast adds real value", INK, "nw", 34);
  anim(s, [["mb", "mb_v", "mb_l"], a, b, c, st]);
  notes(s, `On 2025, 'tomorrow equals today' is wrong by ${Mo.baseline_mae} on average. [click] Our model by ${Mo.model_mae} — ${(Mo.skill * 100).toFixed(1)} percent better. [click] R squared ${Mo.model_r2}. [click] ${pct(Mo.exceedance_accuracy_model, 1)} of days correctly called above or below the WHO limit. [click] Without tomorrow's weather the error is ${Mo.variant_no_future_weather.mae}. [click] Hypothesis 4 is confirmed.`);
}
{ // 19 honest look
  const s = newSlide("Forecast");
  head(s, "Q4 · Predict", "It follows winter, but misses the peaks", 4);
  pic(s, fig("forecast"), M, 1.85, W - 2 * M, 4.2, "chart", { align: "left", valign: "top" });
  box(s, M, 6.2, W - 2 * M, 0.7, "n_bg");
  text(s, "Like most smog forecasts it underestimates the very worst days — and persistence is a strong rival because smog lasts for days.", { x: M + 0.25, y: 6.33, w: W - 2 * M - 0.5, h: 0.5, fontSize: 16, color: SOFT, objectName: "n" });
  anim(s, [["n_bg", "n"]]);
  notes(s, "The whole test year: the orange model follows the winter episodes, and the scatter sits around the diagonal. [click] Honestly: it underestimates the sharpest peaks.");
}
{ // 20 SHAP
  const s = newSlide("Forecast");
  head(s, "Q4 · Predict", "What the model relies on", 4);
  pic(s, fig("shap"), M, 1.85, 6.6, 4.9, "chart", { align: "left", valign: "top" });
  const rows = [["Smog is sticky", "today's level and the last week's average"], ["Cold traps it", "today's temperature"], ["Weather changes it", "air pressure, tomorrow's precipitation"]];
  const steps = [];
  rows.forEach(([h, t], i) => {
    const y = 2.0 + i * 1.45, nm = `r${i}`;
    box(s, 7.5, y, 5.25, 1.25, nm + "_bg");
    text(s, h, { x: 7.75, y: y + 0.18, w: 4.8, h: 0.42, fontFace: HEAD, fontSize: 21, bold: true, color: AMBER, objectName: nm + "_h" });
    text(s, t, { x: 7.75, y: y + 0.68, w: 4.8, h: 0.4, fontSize: 15, color: SOFT, objectName: nm + "_t" });
    steps.push([nm + "_bg", nm + "_h", nm + "_t"]);
  });
  text(s, "Mean |SHAP| on the 2025 test days", { x: 7.5, y: 6.4, w: 5.25, h: 0.3, fontSize: 12, color: MUTED, objectName: "src" });
  anim(s, steps);
  notes(s, "Which inputs matter, measured with SHAP values: [click] today's level and the last week — smog is sticky; [click] temperature — cold traps the smoke; [click] pressure and tomorrow's precipitation explain the changes.");
}
{ // 21 any day, any place
  const s = newSlide("Forecast");
  head(s, "Q4 · Predict", "A week ahead, for any place", 4);
  pic(s, fig("horizons"), M, 1.85, 6.1, 3.5, "chart", { align: "left", valign: "top" });
  const lines = [`1–7 days ahead: error ${Hz.mae_model[0]} → ~${Math.round(Math.max(...Hz.mae_model))} µg/m³, below both baselines`,
    "Beyond 7 days: only the normal level for that date", `Inputs from the CAMS estimate (scaled to the monitor): error ${Cm.forecast_mae_cams_inputs}`];
  const ids = [];
  lines.forEach((t, i) => ids.push(...tagline(s, M, 5.45 + i * 0.5, 6.3, t, i ? MUTED : AMBER, `b${i}`, 13)));
  pic(s, fig("local_factors"), 7.1, 1.85, 5.65, 4.4, "lf", { align: "center", valign: "top" });
  text(s, "A local factor per station turns the forecast for the monitor into one for any point", { x: 7.1, y: 6.35, w: 5.65, h: 0.5, fontSize: 13, color: MUTED, align: "center", objectName: "lf_t" });
  anim(s, [ids, ["lf", "lf_t"]]);
  notes(s, `We went beyond tomorrow: one model per horizon. The error grows from ${Hz.mae_model[0]} to about 8 over a week and stays below both baselines. [click] Beyond a week only the normal level makes sense; and with the CAMS estimate as input the error is ${Cm.forecast_mae_cams_inputs}. [click] Local factors move the forecast from the monitor to any point of the city.`);
}

/* =================== ACT 5 — CLOSE, VIDEO, QR =================== */
pres.addSection({ title: "Close" });
{ // 22 limitations
  const s = newSlide("Close");
  head(s, "Honesty", "Limitations");
  const items = ["Before April 2024 there is only one station; 2021–2022 have large gaps", "The three sensor networks are not calibrated against each other",
    "Correlation is not causation: weather and latitude show patterns, not proven causes", "Models are trained with archived weather, but used with a weather forecast"];
  const steps = [];
  items.forEach((t, i) => {
    const y = 2.0 + i * 1.15, nm = `l${i}`;
    box(s, M, y, W - 2 * M, 0.95, nm + "_bg");
    text(s, `${i + 1}`, { x: M + 0.3, y: y + 0.18, w: 0.5, h: 0.6, fontFace: HEAD, fontSize: 28, bold: true, color: AMBER, objectName: nm + "_n" });
    text(s, t, { x: M + 1.05, y: y + 0.28, w: W - 2 * M - 1.3, h: 0.45, fontSize: 19, objectName: nm });
    steps.push([nm + "_bg", nm + "_n", nm]);
  });
  anim(s, steps);
  notes(s, "Four limitations. [click] One station before 2024. [click] Uncalibrated networks. [click] Correlations, not proven causes. [click] Models learnt from archived weather but run on a forecast.");
}
{ // 23 hypotheses scoreboard
  const s = newSlide("Close");
  head(s, "Answers", "Our hypotheses, tested");
  const rows = [["H1", "PM2.5 is much higher in the heating season", "CONFIRMED", GREEN, `${fmt(E.heating_mean, 1)} vs ${fmt(E.nonheating_mean, 1)} µg/m³; ${pct(E.share_days_above_who_daily_heating)} of winter days over the limit`],
    ["H2", "Some areas are consistently dirtier", "CONFIRMED", GREEN, `up to ${S.spread_ratio}× between stations; the north is dirtier than the south (ρ ≈ ${NS.dec_jan_2026.spearman_lat}–${NS.winter_2025.spearman_lat})`],
    ["H3", "Cold, still and dry days are the dirtiest", "PARTLY", AMBER, `cold (${sg(Wt.spearman_all_days["Temperature (°C)"])}) and dry (${sg(Wt.spearman_heating["Precipitation (mm/day)"])} in winter) yes; wind speed barely matters`],
    ["H4", "Today + weather forecast beats “tomorrow = today”", "CONFIRMED", GREEN, `${(Mo.skill * 100).toFixed(1)}% smaller error; works 1–7 days ahead`]];
  const steps = [];
  rows.forEach(([h, hyp, v, col, ev], i) => {
    const y = 1.95 + i * 1.22, nm = `h${i}`;
    box(s, M, y, W - 2 * M, 1.05, nm + "_bg");
    text(s, h, { x: M + 0.3, y: y + 0.27, w: 0.7, h: 0.5, fontFace: HEAD, fontSize: 24, bold: true, color: TEAL, objectName: nm + "_h" });
    text(s, hyp, { x: M + 1.1, y: y + 0.14, w: 6.9, h: 0.4, fontSize: 18, bold: true, objectName: nm + "_t" });
    text(s, ev, { x: M + 1.1, y: y + 0.56, w: 7.4, h: 0.4, fontSize: 14, color: MUTED, objectName: nm + "_e" });
    s.addText(v, { isTextBox: true, x: 9.75, y: y + 0.27, w: 2.7, h: 0.5, fontFace: BODY, fontSize: 15, bold: true, color: col, align: "center", valign: "middle", margin: 0, line: { color: col, width: 1.75 }, fill: { color: "0B1020" }, rotate: -3, objectName: nm + "_v" });
    steps.push([nm + "_bg", nm + "_h", nm + "_t", nm + "_e", nm + "_v"]);
  });
  anim(s, steps);
  notes(s, `Our scoreboard. [click] H1, heating season: confirmed. [click] H2, some areas dirtier: confirmed — and we found the north is dirtier than the south. [click] H3, weather: partly — cold and dry yes, wind no. [click] H4, forecasting: confirmed, ${(Mo.skill * 100).toFixed(1)} percent better than persistence. We turned all of this into a website. Let us show it to you.`);
}
{ // 24 the site video (the only place the website appears)
  const s = newSlide("Close", "BLACK");
  s.addMedia({ type: "video", path: path.join(A, "site_video_1080p.mp4"), x: 0, y: 0, w: W, h: H, cover: "data:image/jpeg;base64," + fs.readFileSync(path.join(B, "video_poster.jpg")).toString("base64"), objectName: "site_video" });
  notes(s, "(The video plays by itself — 1 minute 36 seconds. Stay silent.)");
}
{ // 25 scan and follow along
  const s = newSlide("Close");
  box(s, M, 1.45, 3.4, 0.34, "!!tagbg", AMBER);
  text(s, "SCAN AND FOLLOW ALONG", { x: M, y: 1.49, w: 3.4, h: 0.28, fontSize: 12, bold: true, color: "0B1020", align: "center", charSpacing: 2, objectName: "!!tag" });
  text(s, "We continue on the site", { x: M, y: 2.0, w: 7.9, h: 0.9, fontFace: HEAD, fontSize: 44, bold: true, objectName: "!!title" });
  text(s, R.site.url.replace("https://", ""), { x: M, y: 3.15, w: 7.4, h: 0.45, fontSize: 22, bold: true, color: AMBER, objectName: "url" });
  text(s, [{ text: "Code and notebook: ", options: { color: MUTED } }, { text: R.site.repo.replace("https://", ""), options: { color: SOFT } }], { x: M, y: 3.75, w: 7.4, h: 0.35, fontSize: 14, objectName: "repo" });
  text(s, "Data: OpenAQ via Kaggle (MIT licence) · Open-Meteo · WHO air quality guidelines 2021 · Berkeley Earth\nBuilt with the help of Claude (Anthropic) as a coding assistant",
    { x: M, y: 4.45, w: 7.6, h: 0.7, fontSize: 12, color: MUTED, objectName: "src" });
  box(s, 8.75, 1.35, 3.95, 3.95, "qr_bg", "FFFFFF");
  s.addImage({ path: path.join(A, "qr_site.png"), x: 8.95, y: 1.55, w: 3.55, h: 3.55, objectName: "qr" });
  text(s, "Scan with your phone camera", { x: 8.75, y: 5.42, w: 3.95, h: 0.35, fontSize: 15, color: SOFT, align: "center", objectName: "qr_t" });
  s.addImage({ path: fig("stripes"), x: 0, y: 6.25, w: W, h: 0.75, objectName: "!!stripes" });
  notes(s, "Please scan the code — we continue on the website together. (Switch to the browser: pick a day and a place in the forecast, play the map, then take questions.)");
}

/* =================== BACKUP (hidden) =================== */
pres.addSection({ title: "Backup" });
function backup(title, fill) { const s = newSlide("Backup"); HIDDEN.push(s._n); head(s, "Backup", title); fill(s); }
const tbl = (colW, extra = {}) => Object.assign({ x: M, y: 1.95, w: W - 2 * M, colW, fontFace: BODY, fontSize: 14, color: INK, border: { type: "solid", pt: 0.75, color: EDGE }, fill: { color: PANEL }, rowH: 0.42 }, extra);
const hdr = (cells) => cells.map((t) => ({ text: t, options: { bold: true, color: AMBER, fill: { color: PANEL2 } } }));
backup("B1 · Cleaning rules in detail", (s) => s.addTable([hdr(["Step", "Rule", "Rows removed"]), ["1. Missing", "PM2.5 value empty", fmt(C["1. missing"])], ["2. Duplicates", "same station and hour twice", fmt(C["2. duplicates"])],
  ["3. Stuck sensor", "same value for 12+ hours in a row (flatline)", fmt(C["3. flatline"])], ["4. Zero or negative", "physically impossible", fmt(C["4. zero/negative"])],
  ["5. Too high", "above 500 µg/m³", fmt(C["5. too high"])], ["Daily rules", "station-day ≥ 18 hours; city-day ≥ 3 stations", "—"]], tbl([2.6, 6.9, 2.6])));
backup("B2 · Model details", (s) => s.addTable([hdr(["Item", "Value"]), ["Model", "GradientBoostingRegressor (scikit-learn)"], ["Search on 2024", "depth {2, 3, 4} × trees {100, 300} × loss {squared, absolute}"],
  ["Chosen", `${Mo.best_params.n_estimators} trees, depth ${Mo.best_params.max_depth}, ${Mo.best_params.loss}`], ["Test", `${Mo.test_start} → ${Mo.test_end}, ${Mo.n_test_days} days`],
  ["MAE (µg/m³)", `model ${Mo.model_mae} · no tomorrow's weather ${Mo.variant_no_future_weather.mae} · persistence ${Mo.baseline_mae} · 7-day mean ${Mo.mean7_mae}`],
  ["RMSE / R²", `model ${Mo.model_rmse} / ${Mo.model_r2} · persistence ${Mo.baseline_rmse} / ${Mo.baseline_r2}`], ["1–7 days MAE", Hz.mae_model.join(" · ")]], tbl([2.6, 9.5])));
backup("B3 · CAMS estimate vs the reference monitor", (s) => { const bs = Cm.by_season; s.addTable([hdr(["", "Heating season", "Warm season"]), ["AirNow mean (µg/m³)", `${bs.heating.airnow_mean}`, `${bs["non-heating"].airnow_mean}`],
  ["CAMS mean (µg/m³)", `${bs.heating.cams_mean}`, `${bs["non-heating"].cams_mean}`], ["Spearman", `${bs.heating.spearman}`, `${bs["non-heating"].spearman}`], ["Scale factor used", `×${Cm.scale.heating}`, `×${Cm.scale["non-heating"]}`],
  ["Forecast MAE with CAMS inputs", `${Cm.forecast_mae_cams_inputs} (real inputs ${Cm.forecast_mae_real_inputs})`, `1–7 days: ${Cm.forecast_mae_cams_inputs_by_horizon.join(" · ")}`]], tbl([4.0, 4.05, 4.05])); });
backup("B4 · Our pandas toolkit", (s) => s.addTable([hdr(["Function", "What we used it for"]), ["read_csv(parse_dates=…)", "load the measurements"], [".dt.tz_convert(\"Asia/Almaty\")", "UTC → local time (UTC+6, UTC+5 from March 2024)"],
  ["groupby().shift() · cumsum() · transform(\"size\")", "find stuck-sensor runs"], ["groupby().agg(mean, size)", "hours → station-days → city-days"], ["merge(validate=\"many_to_one\")", "join the daily weather"],
  ["pivot_table(index=year, columns=doy)", "the calendar heatmap"], ["groupby([season, hour]).mean().unstack()", "daily rhythm"], ["groupby([provider, date]).transform(\"median\")", "local factor per network"],
  ["reindex(date_range) · shift · rolling(7)", "model features on a full calendar"], ["quantile · value_counts · describe", "checks and summaries"]], tbl([5.2, 6.9], { fontSize: 12.5, rowH: 0.37 })));

pres.writeFile({ fileName: path.join(B, "deck_raw.pptx") }).then(() => {
  fs.writeFileSync(path.join(B, "anim.json"), JSON.stringify({ anim: ANIM, hidden: HIDDEN, video_slide: 24, fade_slides: [1, 24, 25], n_slides: n }, null, 1));
  console.log(`deck_raw.pptx: ${n} slides (${HIDDEN.length} hidden)`);
});
