// Almaty Air — static site. All numbers come from data/*.json, exported from the analysis notebook.
import { predict } from "./model.js?v=20261205i";

const WHO = 15;
// one colour scale everywhere (same breakpoints as the notebook/site: 15 WHO, 35, 55, 150)
const BANDS = [
  [15, "Within WHO guideline", "#34d399"],
  [35, "Above guideline", "#facc15"],
  [55, "High", "#fb923c"],
  [150, "Very high", "#ef4444"],
  [Infinity, "Extreme", "#c084fc"],
];
const band = (v) => BANDS.find((b) => v <= b[0]);
const colorOf = (v) => band(v)[2];
const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const FONT = "Inter, system-ui, sans-serif";
const $ = (s) => document.querySelector(s);

async function loadAll() {
  // cache "no-cache": always revalidate, so new code is never mixed with stale data
  const names = ["results", "stations", "monthly", "calendar", "profiles", "shap", "predictions", "months_ref", "weather_typical", "models_h", "local_factors", "doy_normal"];
  const out = {};
  await Promise.all(names.map(async (n) => { out[n] = await (await fetch(`data/${n}.json`, { cache: "no-cache" })).json(); }));
  return out;
}

/* ---------- helpers ---------- */
function whenVisible(el, fn, margin = "120px") {
  if (!("IntersectionObserver" in window)) return fn();
  const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { io.disconnect(); fn(); } }, { rootMargin: margin });
  io.observe(el);
}
function countUp(el, to, { decimals = 0, suffix = "", prefix = "", duration = 1600 } = {}) {
  if (reduced) { el.textContent = prefix + to.toFixed(decimals) + suffix; return; }
  const t0 = performance.now();
  const step = (t) => {
    const p = Math.min(1, (t - t0) / duration);
    const e = 1 - Math.pow(1 - p, 4);
    el.textContent = prefix + (to * e).toFixed(decimals) + suffix;
    if (p < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
function setChip(el, v) {
  const [, label, color] = band(v);
  el.style.color = color;
  el.innerHTML = `<span class="dot"></span><span style="color:var(--text)">${label}</span>`;
}
function chart(el) {
  const c = echarts.init(el, null, { renderer: "canvas" });
  window.addEventListener("resize", () => c.resize());
  return c;
}
const axisStyle = {
  axisLine: { lineStyle: { color: "rgba(255,255,255,.18)" } },
  axisLabel: { color: "#9aa7bd", fontFamily: FONT },
  splitLine: { lineStyle: { color: "rgba(255,255,255,.06)" } },
};
const tooltip = { backgroundColor: "rgba(11,19,34,.95)", borderColor: "rgba(255,255,255,.12)", textStyle: { color: "#e9eef6", fontFamily: FONT } };

/* ---------- 1. hero: haze simulator on canvas ---------- */
function hero(data) {
  const E = data.results.exceedance;
  const worst = Math.max(...data.calendar[Object.keys(data.calendar)[0]].map((d) => d[1] || 0));
  const presets = { summer: E.nonheating_mean, winter: E.heating_mean, worst: Math.round(worst) };
  const canvas = $("#haze"), ctx = canvas.getContext("2d");
  const range = $("#sim-range"); range.max = Math.max(200, presets.worst);
  let target = E.heating_mean, cur = target, mx = 0, W = 0, H = 0, dpr = 1, running = true, t = 0;

  // deterministic pseudo-random so the mountains look the same on every visit
  let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const ridge = (n, rough, base) => { const pts = []; let y = base; for (let i = 0; i <= n; i++) { y += (rnd() - 0.5) * rough; y = Math.max(base - rough * 2.6, Math.min(base + rough, y)); pts.push(y); } return pts; };
  const far = ridge(48, 0.09, 0.43), mid = ridge(40, 0.06, 0.6), near = ridge(30, 0.035, 0.73);
  const buildings = Array.from({ length: 70 }, () => ({ w: 0.008 + rnd() * 0.02, h: 0.03 + rnd() * rnd() * 0.16 }));
  const windows = Array.from({ length: 260 }, () => ({ x: rnd(), y: rnd(), p: rnd() * 6.28 }));
  const parts = Array.from({ length: 700 }, () => ({ x: rnd(), y: rnd(), s: 0.5 + rnd() * 1.9, v: 0.15 + rnd() * 0.6, a: 0.12 + rnd() * 0.5, w: rnd() * 6.28 }));
  const stars = Array.from({ length: 120 }, () => ({ x: rnd(), y: rnd() * 0.35, a: rnd() }));

  const mix = (a, b, k) => a.map((v, i) => Math.round(v + (b[i] - v) * k));
  const rgb = (c, a = 1) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = canvas.clientWidth; H = canvas.clientHeight;
    canvas.width = W * dpr; canvas.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  function drawRidge(pts, color, shift, snow) {
    const step = (W + 80) / (pts.length - 1);
    ctx.beginPath(); ctx.moveTo(-40 + shift, H);
    const off = 0; // on phones the text is tall: move the mountains down so they stay visible
    pts.forEach((y, i) => ctx.lineTo(-40 + i * step + shift, (y + off) * H));
    ctx.lineTo(W + 40 + shift, H); ctx.closePath();
    if (snow) {
      const top = (Math.min(...pts) + off) * H;
      const g = ctx.createLinearGradient(0, top, 0, top + H * 0.12);
      g.addColorStop(0, "#f4f7fb"); g.addColorStop(0.45, "#c9d6e6"); g.addColorStop(1, color);
      ctx.fillStyle = g;
    } else ctx.fillStyle = color;
    ctx.fill();
  }
  function frame() {
    cur += (target - cur) * 0.06;
    const k = Math.min(1, cur / 150);            // 0 clean ... 1 extreme
    t += 0.016;
    // sky: clear dusk -> brown smog
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, rgb(mix([10, 26, 56], [38, 34, 40], k)));
    g.addColorStop(0.55, rgb(mix([58, 103, 160], [110, 90, 78], k)));
    g.addColorStop(0.8, rgb(mix([242, 176, 120], [150, 116, 86], k)));
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    stars.forEach((s) => { ctx.fillStyle = `rgba(255,255,255,${(1 - k * 2.2) * s.a * 0.8})`; ctx.fillRect(s.x * W, s.y * H, 1.3, 1.3); });
    // sun behind the ridge, dimmed by smog
    const sx = W * 0.7 + mx * 10, sy = H * 0.42;
    const sg = ctx.createRadialGradient(sx, sy, 0, sx, sy, H * 0.35);
    sg.addColorStop(0, `rgba(255,236,190,${0.95 - k * 0.6})`); sg.addColorStop(0.12, `rgba(255,200,130,${0.6 - k * 0.35})`); sg.addColorStop(1, "rgba(255,180,100,0)");
    ctx.fillStyle = sg; ctx.fillRect(0, 0, W, H);
    // mountains with atmospheric haze between the layers: the farther, the faster they disappear
    const haze = mix([186, 160, 132], [150, 118, 90], k);
    drawRidge(far, "#5d7391", mx * -8, true);
    ctx.fillStyle = rgb(haze, Math.min(0.97, 0.12 + k * 1.15)); ctx.fillRect(0, 0, W, H);
    drawRidge(mid, "#3b4f69", mx * -16, false);
    ctx.fillStyle = rgb(haze, Math.min(0.9, 0.08 + k * 0.85)); ctx.fillRect(0, 0, W, H);
    drawRidge(near, "#24344a", mx * -26, false);
    // city skyline with twinkling windows
    let x = -20 + mx * -34;
    const ground = H * (W < 700 ? 0.93 : 0.86);
    ctx.fillStyle = "#0d1626";
    buildings.forEach((b) => { const bw = b.w * W, bh = b.h * H; ctx.fillRect(x, ground - bh, bw - 2, bh + H); x += bw; if (x > W + 40) x = -20; });
    windows.forEach((w) => {
      const a = 0.35 + 0.35 * Math.sin(t * 1.2 + w.p);
      ctx.fillStyle = `rgba(255,205,120,${a * (1 - k * 0.5)})`;
      ctx.fillRect(w.x * W, ground - w.y * H * 0.12, 2, 2);
    });
    ctx.fillStyle = "#070c16"; ctx.fillRect(0, ground, W, H - ground);
    // low smog blanket over the city
    const bl = ctx.createLinearGradient(0, H * 0.5, 0, H);
    bl.addColorStop(0, rgb(haze, 0)); bl.addColorStop(1, rgb(haze, 0.15 + k * 0.6));
    ctx.fillStyle = bl; ctx.fillRect(0, 0, W, H);
    // PM2.5 particles: their number follows the level
    const n = Math.round(30 + k * 640);
    for (let i = 0; i < n; i++) {
      const p = parts[i];
      if (!reduced) { p.x -= p.v * 0.0006; if (p.x < -0.02) p.x = 1.02; }
      const y = p.y * H + Math.sin(t * 0.8 + p.w) * 6;
      ctx.fillStyle = `rgba(255,240,220,${p.a * (0.4 + k * 0.6)})`;
      ctx.beginPath(); ctx.arc(p.x * W, y, p.s, 0, 6.283); ctx.fill();
    }
    if (running && !reduced) requestAnimationFrame(frame);
  }
  function setLevel(v, source) {
    target = v; range.value = Math.round(v);
    countUp($("#sim-value"), v, { decimals: v % 1 ? 1 : 0, suffix: "", duration: reduced ? 0 : 700 });
    setTimeout(() => { $("#sim-value").innerHTML = `${v % 1 ? v.toFixed(1) : Math.round(v)}<small>µg/m³</small>`; }, reduced ? 0 : 720);
    setChip($("#sim-band"), v);
    $("#sim-cigs").textContent = `≈ ${(v / 22).toFixed(1)} cigarettes / day`;
    document.querySelectorAll("[data-preset]").forEach((b) => b.classList.toggle("on", b.dataset.preset === source));
    if (reduced) frame();
  }
  document.querySelectorAll("[data-preset]").forEach((b) => b.addEventListener("click", () => setLevel(presets[b.dataset.preset], b.dataset.preset)));
  range.addEventListener("input", () => setLevel(+range.value, null));
  window.addEventListener("mousemove", (e) => { mx = e.clientX / window.innerWidth - 0.5; });
  window.addEventListener("resize", resize);
  new IntersectionObserver((es) => { const vis = es[0].isIntersecting; if (vis && !running) { running = true; requestAnimationFrame(frame); } running = vis; }).observe(canvas);
  resize(); setLevel(presets.winter, "winter"); requestAnimationFrame(frame);
  const D = data.results.data;
  $("#hero-lead").innerHTML = `We cleaned <b>${D.n_rows_clean.toLocaleString("en")}</b> hourly PM2.5 readings from <b>${D.n_stations_used}</b> stations (${D.period_start.slice(0, 4)}-${D.period_end.slice(0, 4)}) to find out when, where and why the city disappears into smog. Try the slider.`;
}

/* ---------- 2. KPI counters ---------- */
function kpis(R) {
  const E = R.exceedance, H = R.hours, M = R.model;
  const items = [
    [E.share_days_above_who_daily_heating * 100, 0, "%", "of heating-season days above the WHO 24-hour guideline", "#ef4444"],
    [E.heating_mean, 1, "", `µg/m³ average in winter, against ${E.nonheating_mean} in summer`, "#fb923c"],
    [E.annual_mean_by_year["2025"] / E.who_annual, 1, "×", "the WHO annual guideline, even in the best-covered years", "#facc15"],
    [M.skill * 100, 0, "%", `smaller forecast error than "tomorrow = today"`, "#60a5fa"],
  ];
  const box = $("#kpis");
  box.innerHTML = items.map(([, , , t, c], i) => `<div class="card kpi reveal d${i}"><div class="bar" style="background:${c};color:${c}"></div><div class="n" data-i="${i}">0</div><div class="t">${t}</div></div>`).join("");
  whenVisible(box, () => items.forEach(([v, d, s], i) => countUp(box.querySelector(`[data-i="${i}"]`), v, { decimals: d, suffix: s })), "0px");
}

/* ---------- 3. a year in one breath (polar) ---------- */
function yearChart(data) {
  const m = data.months_ref;
  const worst = m.reduce((a, b) => (b.mean > a.mean ? b : a)), best = m.reduce((a, b) => (b.mean < a.mean ? b : a));
  $("#year-note-title").textContent = `${MONTHS[worst.month - 1]} is ${(worst.mean / best.mean).toFixed(1)}× dirtier than ${MONTHS[best.month - 1]}`;
  $("#year-note").textContent = `In ${MONTHS[worst.month - 1]} the average day reaches ${worst.mean} µg/m³ and ${Math.round(worst.share_above * 100)}% of days break the WHO guideline; in ${MONTHS[best.month - 1]} it is ${best.mean} µg/m³. The heating season (October-March) is when the city disappears.`;
  whenVisible($("#chart-year"), () => {
    const c = chart($("#chart-year"));
    c.setOption({
      tooltip: { ...tooltip, formatter: (p) => `${MONTHS[p.dataIndex]}<br><b>${p.value} µg/m³</b>` },
      angleAxis: { type: "category", data: MONTHS, startAngle: 90, axisLine: { lineStyle: { color: "rgba(255,255,255,.15)" } }, axisLabel: { color: "#c9d2e1", fontFamily: FONT }, axisTick: { show: false } },
      radiusAxis: { max: Math.ceil(worst.mean / 10) * 10, axisLabel: { color: "#6b7890", fontSize: 10 }, axisLine: { show: false }, splitLine: { lineStyle: { color: "rgba(255,255,255,.06)" } } },
      polar: { radius: ["12%", "82%"] },
      series: [
        { type: "bar", coordinateSystem: "polar", roundCap: true, barWidth: "62%",
          data: m.map((d) => ({ value: d.mean, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: colorOf(d.mean) }, { offset: 1, color: colorOf(d.mean) + "66" }]), shadowBlur: 18, shadowColor: colorOf(d.mean) } })),
          animationDelay: (i) => i * 90, animationDuration: 1200, animationEasing: "cubicOut" },
        { type: "line", coordinateSystem: "polar", data: [...m.map(() => WHO), WHO], symbol: "none", lineStyle: { color: "#fff", type: "dashed", width: 1.4 }, silent: true, z: 5 },
      ],
    });
  });
}

/* ---------- 4. calendar ---------- */
function calendarChart(data) {
  const sel = $("#cal-series"), yearsBox = $("#cal-years");
  Object.keys(data.calendar).forEach((k) => sel.add(new Option(k, k)));
  let c;
  const pieces = [{ max: 15, color: "#34d399", label: "≤ 15 WHO" }, { min: 15, max: 35, color: "#facc15", label: "15-35" }, { min: 35, max: 55, color: "#fb923c", label: "35-55" }, { min: 55, max: 150, color: "#ef4444", label: "55-150" }, { min: 150, color: "#c084fc", label: "> 150" }];
  function draw(year) {
    const rows = data.calendar[sel.value].filter((d) => d[0].startsWith(String(year)) && d[1] != null);
    const above = rows.filter((d) => d[1] > WHO).length;
    $("#cal-note").textContent = `${year}: ${rows.length} days with data, ${Math.round((above / Math.max(rows.length, 1)) * 100)}% of them above the WHO 24-hour guideline. ${sel.value.startsWith("Reference") ? "One station: the AirNow reference monitor." : "Mean of station daily means, at least 3 stations per day."}`;
    yearsBox.querySelectorAll(".btn").forEach((b) => b.classList.toggle("on", +b.dataset.y === year));
    c.setOption({
      tooltip: { ...tooltip, formatter: (p) => `${p.value[0]}<br><b>${p.value[1]} µg/m³</b>` },
      visualMap: { type: "piecewise", pieces, orient: "horizontal", left: "center", bottom: 0, textStyle: { color: "#9aa7bd", fontFamily: FONT }, itemWidth: 14, itemHeight: 10 },
      calendar: { range: String(year), top: 30, left: 36, right: 10, cellSize: ["auto", 17], splitLine: { lineStyle: { color: "rgba(255,255,255,.18)", width: 1 } },
        itemStyle: { color: "rgba(255,255,255,.035)", borderColor: "#060a13", borderWidth: 2 }, yearLabel: { show: false },
        dayLabel: { color: "#6b7890", fontFamily: FONT, firstDay: 1, nameMap: ["S", "M", "T", "W", "T", "F", "S"] }, monthLabel: { color: "#9aa7bd", fontFamily: FONT } },
      series: [{ type: "heatmap", coordinateSystem: "calendar", data: rows, animationDuration: 800 }],
    }, true);
  }
  function years() {
    const ys = [...new Set(data.calendar[sel.value].map((d) => +d[0].slice(0, 4)))];
    yearsBox.innerHTML = ys.map((y) => `<button class="btn" data-y="${y}">${y}</button>`).join("");
    yearsBox.querySelectorAll(".btn").forEach((b) => b.addEventListener("click", () => draw(+b.dataset.y)));
    draw(ys.includes(2025) ? 2025 : ys[ys.length - 1]);
  }
  whenVisible($("#chart-cal"), () => { c = chart($("#chart-cal")); sel.addEventListener("change", years); years(); });
}

/* ---------- 5. smog surface map ---------- */
// Continuous colour for the surface: same stops as the CSS legend (0-15 green, 35 yellow, 55 orange, 100 red, 150 purple).
const SURF_STOPS = [[0, [52, 211, 153]], [15, [52, 211, 153]], [35, [250, 204, 21]], [55, [251, 146, 60]], [100, [239, 68, 68]], [150, [192, 132, 252]]];
function rgbOf(v) {
  if (v >= 150) return SURF_STOPS[SURF_STOPS.length - 1][1];
  for (let i = 1; i < SURF_STOPS.length; i++) {
    const [b, cb] = SURF_STOPS[i];
    if (v <= b) { const [a, ca] = SURF_STOPS[i - 1]; const k = (v - a) / (b - a || 1); return ca.map((c, j) => c + (cb[j] - c) * k); }
  }
}
const BBOX = { w: 76.50, e: 77.35, s: 43.03, n: 43.58 }; // wide enough that the surface always fades out before the edge
const KM_LAT = 110.54, KM_LON = 111.32 * Math.cos((43.25 * Math.PI) / 180);
// Inverse-distance weighting: the estimate at a point is a weighted mean of station values, weight 1/d².
function idw(pts, lon, lat) {
  let num = 0, den = 0, dmin = Infinity;
  for (const p of pts) {
    const dx = (lon - p.lon) * KM_LON, dy = (lat - p.lat) * KM_LAT, d2 = dx * dx + dy * dy;
    if (d2 < 1e-6) return { v: p.v, d: 0 };
    const w = 1 / d2; num += w * p.v; den += w; if (d2 < dmin) dmin = d2;
  }
  return { v: num / den, d: Math.sqrt(dmin) };
}
function surfaceImage(pts, W = 300, H = 260) {
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const ctx = cv.getContext("2d"), img = ctx.createImageData(W, H);
  for (let y = 0; y < H; y++) {
    const lat = BBOX.n - ((y + 0.5) / H) * (BBOX.n - BBOX.s);
    for (let x = 0; x < W; x++) {
      const lon = BBOX.w + ((x + 0.5) / W) * (BBOX.e - BBOX.w);
      const { v, d } = idw(pts, lon, lat);
      // fade out far from any station: the estimate there is a guess
      const t = Math.min(1, Math.max(0, (d - 1.5) / 3.5)), a = 1 - t * t * (3 - 2 * t); // smoothstep: solid within 1.5 km, gone at 5 km
      const c = rgbOf(v), i = (y * W + x) * 4;
      img.data[i] = c[0]; img.data[i + 1] = c[1]; img.data[i + 2] = c[2]; img.data[i + 3] = Math.round(a * 255);
    }
  }
  ctx.putImageData(img, 0, 0);
  return cv.toDataURL();
}

function mapSection(data) {
  const all = data.monthly.months;
  const stCount = (m) => Object.values(data.monthly.values).filter((bm) => bm[m] && bm[m][0] != null).length;
  // before April 2024 the dataset has only the AirNow monitor: a single point cannot make a city map
  const months = all.filter((m) => stCount(m) >= 5);
  const slider = $("#map-month"); slider.max = months.length - 1;
  slider.value = Math.max(0, months.indexOf("2025-01"));
  const hourSel = $("#map-hour");
  for (let h = 0; h < 24; h++) hourSel.add(new Option(`${String(h).padStart(2, "0")}:00`, h));
  const st = Object.fromEntries(data.stations.map((s) => [s.id, s]));
  let pts = [];
  function points() {
    const month = months[+slider.value], hi = +hourSel.value + 1;
    pts = [];
    for (const [sid, byMonth] of Object.entries(data.monthly.values)) {
      const v = byMonth[month] && byMonth[month][hi];
      if (v == null || !st[sid]) continue;
      pts.push({ lon: st[sid].lon, lat: st[sid].lat, v, name: st[sid].name, provider: st[sid].provider });
    }
    $("#map-label").textContent = new Date(month + "-01").toLocaleString("en", { month: "long", year: "numeric" });
    $("#map-count").textContent = `${pts.length} stations · ${hourSel.value === "-1" ? "all day" : hourSel.options[hourSel.selectedIndex].text}`;
    return pts;
  }
  const props = (p) => ({ ...p, color: colorOf(p.v), band: band(p.v)[1], h: Math.min(p.v, 220) * 32 });
  const geo = () => ({ type: "FeatureCollection", features: pts.map((p) => ({ type: "Feature",
    geometry: { type: "Point", coordinates: [p.lon, p.lat] }, properties: props(p) })) });
  const ring = (lon, lat, r = 230) => {
    const dx = r / (KM_LON * 1000), dy = r / (KM_LAT * 1000), out = [];
    for (let i = 0; i <= 16; i++) { const a = (i / 16) * 2 * Math.PI; out.push([lon + dx * Math.cos(a), lat + dy * Math.sin(a)]); }
    return [out];
  };
  const colGeo = () => ({ type: "FeatureCollection", features: pts.map((p) => ({ type: "Feature",
    geometry: { type: "Polygon", coordinates: ring(p.lon, p.lat) }, properties: props(p) })) });
  const corners = [[BBOX.w, BBOX.n], [BBOX.e, BBOX.n], [BBOX.e, BBOX.s], [BBOX.w, BBOX.s]];
  whenVisible($("#map"), () => {
    if (!window.maplibregl) { $("#map").innerHTML = "<p class='muted' style='padding:20px'>The map library could not be loaded.</p>"; return; }
    const map = new maplibregl.Map({
      container: "map", style: "https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
      center: [76.92, 43.255], zoom: 10.6, pitch: 0, bearing: 0, attributionControl: { compact: true }, cooperativeGestures: true,
    });
    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "top-right");
    map.on("load", () => {
      points();
      // put the smog under the labels so street and district names stay readable
      const firstSymbol = map.getStyle().layers.find((l) => l.type === "symbol")?.id;
      map.addSource("surf", { type: "image", url: surfaceImage(pts), coordinates: corners });
      map.addLayer({ id: "surf", type: "raster", source: "surf", paint: { "raster-opacity": 0.74, "raster-resampling": "linear", "raster-fade-duration": 0 } }, firstSymbol);
      map.addSource("st", { type: "geojson", data: geo() });
      map.addSource("cols", { type: "geojson", data: colGeo() });
      map.addLayer({ id: "cols", type: "fill-extrusion", source: "cols", layout: { visibility: "none" }, paint: {
        "fill-extrusion-color": ["get", "color"], "fill-extrusion-height": ["get", "h"], "fill-extrusion-base": 0,
        "fill-extrusion-opacity": 0.88, "fill-extrusion-height-transition": { duration: 700 } } });
      map.addLayer({ id: "dots", type: "circle", source: "st", paint: {
        "circle-radius": ["interpolate", ["linear"], ["zoom"], 10, 3.5, 14, 7], "circle-color": ["get", "color"],
        "circle-stroke-color": "#0b1322", "circle-stroke-width": 1.5 } });
      let mode = "surface";
      const probe = $("#map-probe"); // hover readout: the estimated value at that point of the city
      const update = () => {
        points();
        map.getSource("surf").updateImage({ url: surfaceImage(pts), coordinates: corners });
        map.getSource("st").setData(geo());
        map.getSource("cols").setData(colGeo());
        $("#map-probe").textContent = "";
      };
      // fast slider drags: redraw at most every 150 ms (a newer image would abort the one still loading)
      let busy = false, again = false;
      const schedule = () => {
        if (busy) { again = true; return; }
        busy = true; update();
        setTimeout(() => { busy = false; if (again) { again = false; schedule(); } }, 150);
      };
      slider.addEventListener("input", schedule); hourSel.addEventListener("change", schedule);
      let timer = null;
      $("#map-play").addEventListener("click", () => {
        if (timer) { clearInterval(timer); timer = null; $("#map-play").textContent = "▶ Play"; return; }
        $("#map-play").textContent = "❚❚ Pause";
        timer = setInterval(() => { slider.value = (+slider.value + 1) % months.length; schedule(); }, 1100);
      });
      // two views: a continuous surface over the whole city, or the stations as 3D towers
      document.querySelectorAll("#map-mode .btn").forEach((b) => b.addEventListener("click", () => {
        mode = b.dataset.mode;
        document.querySelectorAll("#map-mode .btn").forEach((x) => x.classList.toggle("on", x === b));
        const cols = mode === "columns";
        map.setLayoutProperty("cols", "visibility", cols ? "visible" : "none");
        map.setLayoutProperty("surf", "visibility", cols ? "none" : "visible");
        map.setLayoutProperty("dots", "visibility", cols ? "none" : "visible");
        probe.textContent = "";
        $("#map-mode-note").textContent = cols ? "Every column is a station: height and colour show the month's average PM2.5."
          : "Colour between sensors is estimated from the nearest ones; hover anywhere to read it.";
        map.easeTo({ pitch: cols ? 58 : 0, bearing: cols ? -18 : 0, zoom: cols ? 10.7 : 10.6, duration: 1200 });
      }));
      map.on("mousemove", (e) => {
        if (mode !== "surface") return;
        const { lng, lat } = e.lngLat;
        if (!pts.length || lng < BBOX.w || lng > BBOX.e || lat < BBOX.s || lat > BBOX.n) { probe.textContent = ""; return; }
        const { v, d } = idw(pts, lng, lat);
        probe.innerHTML = d > 5 ? "Too far from any sensor to estimate"
          : `<span style="color:${colorOf(v)}">●</span> Here ≈ <b>${v.toFixed(0)}</b> µg/m³ · ${band(v)[1]} · nearest sensor ${d.toFixed(1)} km`;
      });
      map.on("mouseout", () => (probe.textContent = ""));
      const popup = (e) => {
        const p = e.features[0].properties;
        new maplibregl.Popup({ closeButton: false }).setLngLat(e.lngLat)
          .setHTML(`<b>${p.name}</b><br>${p.provider}<br><span style="color:${p.color}">●</span> ${(+p.v).toFixed(1)} µg/m³ · ${p.band}`).addTo(map);
      };
      for (const id of ["dots", "cols"]) {
        map.on("click", id, popup);
        map.on("mouseenter", id, () => (map.getCanvas().style.cursor = "pointer"));
        map.on("mouseleave", id, () => (map.getCanvas().style.cursor = ""));
      }
    });
  }, "200px");
}

/* ---------- 6. best hours ---------- */
function hoursSection(data) {
  const sel = $("#hours-station");
  const ids = Object.keys(data.profiles).filter((id) => data.stations.find((s) => s.id === id));
  const name = (id) => { const s = data.stations.find((x) => x.id === id); return `${s.name} (${s.provider})`; };
  ids.sort((a, b) => (a === "8876" ? -1 : b === "8876" ? 1 : name(a).localeCompare(name(b))));
  ids.forEach((id) => sel.add(new Option(name(id), id)));
  let season = "heating", c;
  const fmt = (h) => `${String(h).padStart(2, "0")}:00`;
  function draw() {
    const prof = (data.profiles[sel.value] || {})[season];
    const chips = $("#hours-chips");
    if (!prof || prof.every((v) => v == null)) {
      chips.innerHTML = `<span class="chip">No data for this station in this season. Try the other season.</span>`;
      c.clear(); return;
    }
    const valid = prof.map((v, h) => [h, v]).filter((d) => d[1] != null).sort((a, b) => a[1] - b[1]);
    chips.innerHTML = `<span class="chip" style="color:#34d399"><span class="dot"></span><span style="color:var(--text)">Cleanest ${valid.slice(0, 3).map((d) => d[0]).sort((a, b) => a - b).map(fmt).join(", ")}</span></span>`
      + `<span class="chip" style="color:#ef4444"><span class="dot"></span><span style="color:var(--text)">Worst ${valid.slice(-3).map((d) => d[0]).sort((a, b) => a - b).map(fmt).join(", ")}</span></span>`;
    c.setOption({
      grid: { left: 44, right: 10, top: 20, bottom: 36 }, tooltip: { ...tooltip, trigger: "axis", valueFormatter: (v) => (v == null ? "no data" : `${v} µg/m³`) },
      xAxis: { type: "category", data: prof.map((_, h) => fmt(h)), ...axisStyle, axisLabel: { ...axisStyle.axisLabel, interval: 2 } },
      yAxis: { type: "value", name: "µg/m³", nameTextStyle: { color: "#6b7890" }, ...axisStyle },
      series: [{ type: "bar", data: prof.map((v) => ({ value: v, itemStyle: { color: v == null ? "transparent" : colorOf(v), borderRadius: [6, 6, 0, 0] } })),
        markLine: { silent: true, symbol: "none", data: [{ yAxis: WHO }], lineStyle: { color: "#fff", type: "dashed" }, label: { color: "#fff", formatter: "WHO 15" } },
        animationDelay: (i) => i * 25 }],
    });
  }
  document.querySelectorAll("[data-season]").forEach((b) => b.addEventListener("click", () => {
    season = b.dataset.season; document.querySelectorAll("[data-season]").forEach((x) => x.classList.toggle("on", x === b)); draw();
  }));
  whenVisible($("#chart-hours"), () => { c = chart($("#chart-hours")); sel.addEventListener("change", draw); draw(); });
}

/* ---------- 7. why ---------- */
function whySection(data) {
  const top = data.shap.slice(0, 10).reverse();
  whenVisible($("#chart-shap"), () => {
    chart($("#chart-shap")).setOption({
      grid: { left: 10, right: 30, top: 10, bottom: 30, containLabel: true }, tooltip: { ...tooltip, valueFormatter: (v) => `${v} µg/m³` },
      xAxis: { type: "value", name: "average effect on the forecast, µg/m³", nameLocation: "middle", nameGap: 26, nameTextStyle: { color: "#6b7890" }, ...axisStyle },
      yAxis: { type: "category", data: top.map((d) => d.label), ...axisStyle, axisLabel: { color: "#c9d2e1", fontFamily: FONT } },
      series: [{ type: "bar", data: top.map((d) => d.value), barWidth: "58%",
        itemStyle: { borderRadius: [0, 8, 8, 0], color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [{ offset: 0, color: "#7c2d12" }, { offset: 1, color: "#f5a524" }]), shadowBlur: 14, shadowColor: "rgba(245,165,36,.35)" },
        animationDelay: (i) => (9 - i) * 80, animationDuration: 1100 }],
    });
  });
  const W = data.results.weather;
  const ic = {
    sticky: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12h4l3-8 4 16 3-8h4"/></svg>',
    cold: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/></svg>',
    snow: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2v20M4.9 4.9l14.2 14.2M2 12h20M4.9 19.1L19.1 4.9"/></svg>',
  };
  $("#why-cards").innerHTML = [
    [ic.sticky, "Smog is sticky", "Today's level and the last week's average matter most: a smoggy day is usually followed by another. That is why \"tomorrow = today\" is a strong baseline."],
    [ic.cold, "Cold means smog", `Colder days are dirtier (Spearman ρ = ${W.spearman_all_days["Temperature (°C)"]} over the year, ${W.spearman_heating["Temperature (°C)"]} in winter): more heating, and cold air near the ground traps the smoke.`],
    [ic.snow, "Snow and rain wash it out", `In the heating season precipitation goes with cleaner air (ρ = ${W.spearman_heating["Precipitation (mm/day)"]}). Correlation is not causation: weather and heating change together.`],
  ].map(([i, h, p], k) => `<div class="card reveal d${k}"><div class="icon">${i}</div><h3>${h}</h3><p class="muted">${p}</p></div>`).join("");
}

/* ---------- 8. cigarettes ---------- */
function feelSection(data) {
  const E = data.results.exceedance;
  const worst = Math.max(...data.calendar[Object.keys(data.calendar)[0]].map((d) => d[1] || 0));
  const presets = { summer: E.nonheating_mean, winter: E.heating_mean, worst: Math.round(worst) };
  const range = $("#feel-range"), box = $("#cigs");
  range.max = Math.max(220, presets.worst);
  box.innerHTML = Array.from({ length: 20 }, () => '<div class="cig"><div class="part"></div></div>').join("");
  function set(v, key) {
    const n = v / 22;
    range.value = v; $("#feel-v").textContent = v % 1 ? v.toFixed(1) : v;
    $("#feel-n").textContent = n.toFixed(1);
    $("#feel-season").textContent = `${band(v)[1]} · ≈ ${Math.round(n * 182)} cigarettes over a 182-day heating season`;
    [...box.children].forEach((el, i) => {
      el.classList.toggle("lit", i + 1 <= Math.floor(n));
      el.querySelector(".part").style.width = i === Math.floor(n) ? `${(n % 1) * 100}%` : "0";
    });
    document.querySelectorAll("[data-v]").forEach((b) => b.classList.toggle("on", b.dataset.v === key));
  }
  document.querySelectorAll("[data-v]").forEach((b) => b.addEventListener("click", () => set(presets[b.dataset.v], b.dataset.v)));
  range.addEventListener("input", () => set(+range.value, null));
  set(presets.winter, "winter");
}

/* ---------- 9. forecast in the browser ---------- */
// Almaty date (UTC+5) of a UTC timestamp string from Open-Meteo, and date arithmetic on "YYYY-MM-DD"
const almatyDate = (t) => new Date(new Date(t + "Z").getTime() + 5 * 3600e3).toISOString().slice(0, 10);
const shiftDate = (d, k) => new Date(Date.parse(d) + k * 864e5).toISOString().slice(0, 10);
const almatyToday = () => new Date(Date.now() + 5 * 3600e3).toISOString().slice(0, 10);
const isHeatingMonth = (m) => [10, 11, 12, 1, 2, 3].includes(m);
const seasonOfDate = (d) => (isHeatingMonth(+d.slice(5, 7)) ? "heating" : "non-heating");
const dayOfYear = (d) => Math.round((Date.parse(d) - Date.parse(d.slice(0, 4) + "-01-01")) / 864e5) + 1;
const niceDate = (d) => new Date(d + "T12:00:00Z").toLocaleDateString("en", { weekday: "short", day: "numeric", month: "short", timeZone: "UTC" });

async function liveWeather() {
  // Open-Meteo forecast (free, no key) for today .. today+8; UTC hours are grouped into Almaty dates (UTC+5)
  const vars = ["temperature_2m", "relative_humidity_2m", "wind_speed_10m", "wind_direction_10m", "precipitation", "surface_pressure"];
  const url = `https://api.open-meteo.com/v1/forecast?latitude=43.238&longitude=76.945&hourly=${vars.join(",")}&timezone=GMT&wind_speed_unit=ms&past_days=1&forecast_days=10`;
  const r = await fetch(url); if (!r.ok) throw new Error("weather");
  const j = (await r.json()).hourly, acc = {};
  j.time.forEach((t, i) => {
    if (j.temperature_2m[i] == null) return;
    const a = (acc[almatyDate(t)] ||= { n: 0, t: 0, rh: 0, ws: 0, s: 0, c: 0, p: 0, pr: 0 });
    const rad = (j.wind_direction_10m[i] * Math.PI) / 180;
    a.n++; a.t += j.temperature_2m[i]; a.rh += j.relative_humidity_2m[i]; a.ws += j.wind_speed_10m[i];
    a.s += Math.sin(rad); a.c += Math.cos(rad); a.p += j.precipitation[i]; a.pr += j.surface_pressure[i];
  });
  const days = {};
  for (const [d, a] of Object.entries(acc)) if (a.n >= 20)
    days[d] = { w_temp_c: a.t / a.n, w_rh: a.rh / a.n, w_wind_ms: a.ws / a.n, w_wind_sin: a.s / a.n, w_wind_cos: a.c / a.n, w_precip_mm: a.p, w_pressure_hpa: a.pr / a.n };
  if (!days[almatyToday()]) throw new Error("incomplete");
  return days;
}
async function liveCams(scale) {
  // CAMS model estimate of PM2.5 (Open-Meteo air-quality API, free, no key), scaled per season to the
  // AirNow monitor with factors fitted on 2022-2024 (scripts/compare_cams.py)
  const url = "https://air-quality-api.open-meteo.com/v1/air-quality?latitude=43.238&longitude=76.945&hourly=pm2_5&timezone=GMT&past_days=8&forecast_days=2";
  const r = await fetch(url); if (!r.ok) throw new Error("cams");
  const h = (await r.json()).hourly, days = {};
  h.time.forEach((t, i) => { if (h.pm2_5[i] == null) return; (days[almatyDate(t)] ||= []).push(h.pm2_5[i]); });
  const today = almatyToday();
  const val = (d) => {
    const a = days[d]; if (!a || a.length < 20) return null;
    return scale[seasonOfDate(d)] * a.reduce((x, y) => x + y, 0) / a.length;
  };
  const lag0 = val(today), lag1 = val(shiftDate(today, -1)), lag2 = val(shiftDate(today, -2));
  const week = [0, 1, 2, 3, 4, 5, 6].map((k) => val(shiftDate(today, -k))).filter((v) => v != null);
  if (lag0 == null || lag1 == null || lag2 == null || week.length < 3) throw new Error("cams incomplete");
  return { pm25_lag0: lag0, pm25_lag1: lag1, pm25_lag2: lag2, pm25_roll7: week.reduce((x, y) => x + y, 0) / week.length };
}

function forecastSection(data) {
  const M = data.results.model, H = data.results.horizons, C = data.results.cams;
  const models = data.models_h, range = $("#fc-range"), today = almatyToday();
  const REF = "8876", CENTRE = { lat: 43.238, lon: 76.945, label: "Almaty centre" };
  let weather = null, cams = null, useCams = false, gauge = null;
  let day = shiftDate(today, 1), place = { ...CENTRE };

  /* --- place: local factor (inverse-distance weighted between stations) and the nearest station's hour profile --- */
  const km = (a, b) => Math.hypot((a.lon - b.lon) * KM_LON, (a.lat - b.lat) * KM_LAT);
  const st = Object.fromEntries(data.stations.map((s) => [s.id, s]));
  function localFactor(p, season) {
    let num = 0, den = 0, dmin = Infinity, near = null;
    for (const f of data.local_factors) {
      if (f.season !== season) continue;
      const d = km(p, f);
      if (d < dmin) { dmin = d; near = f; }
      if (d > 8) continue;
      const w = 1 / Math.max(d, 0.3) ** 2; num += w * f.f; den += w;
    }
    if (!den || dmin > 5) return { f: 1, dmin, near: null };   // far from sensors: a typical place
    return { f: num / den, dmin, near };
  }
  function hourProfile(p, season) {
    let best = null, dmin = Infinity;
    for (const [sid, by] of Object.entries(data.profiles)) {
      const prof = by[season], s = st[sid];
      if (!prof || !s || prof.filter((v) => v != null).length < 20) continue;
      const d = km(p, s); if (d < dmin) { dmin = d; best = sid; }
    }
    const sid = dmin <= 3 ? best : REF;
    return { sid, prof: (data.profiles[sid] || {})[season] };
  }

  /* --- the forecast for (day, place) --- */
  function inputs() {
    if (useCams && cams) return cams;
    const p = +range.value; return { pm25_lag0: p, pm25_lag1: p, pm25_lag2: p, pm25_roll7: p };
  }
  function compute() {
    const h = Math.round((Date.parse(day) - Date.parse(today)) / 864e5), season = seasonOfDate(day);
    const typical = data.weather_typical;
    const wToday = (weather && weather[today]) || typical[seasonOfDate(today)];
    const wDay = (weather && weather[day]) || typical[season];
    const loc = localFactor(place, season);
    let ref, kind, err;
    if (h >= 1 && h <= 7) {
      const m = +today.slice(5, 7), r = { ...inputs(), month_sin: Math.sin((2 * Math.PI * m) / 12), month_cos: Math.cos((2 * Math.PI * m) / 12), is_heating: isHeatingMonth(m) ? 1 : 0 };
      for (const [k, v] of Object.entries(wToday)) r[k] = v;
      for (const [k, v] of Object.entries(wDay)) r["next_" + k] = v;
      ref = Math.max(0, predict(models[h - 1], r));
      kind = "forecast";
      err = useCams && C ? C.forecast_mae_cams_inputs_by_horizon[h - 1] : H.mae_model[h - 1];
    } else {
      ref = data.doy_normal[Math.min(dayOfYear(day), 366) - 1];
      kind = "normal";
      err = H.mae_normal.reduce((a, b) => a + b, 0) / H.mae_normal.length;
    }
    return { h, season, ref, y: ref * loc.f, loc, kind, err, liveWeather: !!(weather && weather[day]), hours: hourProfile(place, season) };
  }
  function render() {
    $("#fc-today").textContent = range.value;
    const R = compute(), y = R.y, [, label, color] = band(y);
    gauge && gauge.setOption({ series: [{ data: [{ value: Math.round(y), name: R.kind === "forecast" ? "µg/m³ forecast" : "µg/m³ normal level" }], detail: { color }, progress: { itemStyle: { color, shadowBlur: 18, shadowColor: color } } }] });
    const where = place.label + (R.loc.near ? ` · local factor ×${R.loc.f.toFixed(2)}` : " · far from sensors, city-typical value");
    let hoursHtml = "";
    if (R.hours.prof) {
      const valid = R.hours.prof.map((v, hh) => [hh, v]).filter((d) => d[1] != null);
      const mean = valid.reduce((a, d) => a + d[1], 0) / valid.length;
      const sorted = valid.map(([hh, v]) => [hh, (v / mean) * y]).sort((a, b) => a[1] - b[1]);
      const fmtH = (hh) => `${String(hh).padStart(2, "0")}:00`;
      hoursHtml = `<div class="hours-chips" style="margin-top:12px"><span class="chip" style="color:#34d399"><span class="dot"></span><span style="color:var(--text)">Best hours ${sorted.slice(0, 3).map((d) => d[0]).sort((a, b) => a - b).map(fmtH).join(", ")}</span></span>`
        + `<span class="chip" style="color:#ef4444"><span class="dot"></span><span style="color:var(--text)">Avoid ${sorted.slice(-3).map((d) => d[0]).sort((a, b) => a - b).map(fmtH).join(", ")}</span></span></div>`
        + `<p class="muted" style="font-size:.8rem;margin-top:6px">Hours follow the past ${R.season === "heating" ? "heating-season" : "warm-season"} pattern at ${st[R.hours.sid] ? st[R.hours.sid].name : "the reference monitor"}.</p>`;
    }
    const what = R.kind === "forecast"
      ? `Forecast ${R.h} day${R.h > 1 ? "s" : ""} ahead${R.liveWeather ? " with the live weather forecast" : " with typical weather (live weather unavailable)"}. Typical error on 2025: ±${R.err.toFixed(1)} µg/m³.`
      : `More than 7 days ahead nobody can forecast smog, so this is the <b>normal level</b> for this time of year (2020-2024), not a forecast. Typical deviation: ±${R.err.toFixed(1)} µg/m³.`;
    $("#fc-result").innerHTML = `<div class="fc-head"><span class="chip" style="color:${color}"><span class="dot"></span><span style="color:var(--text)">${label}</span></span>`
      + `<span class="chip">≈ ${(y / 22).toFixed(1)} cigarettes</span></div>`
      + `<h3 style="margin:12px 0 4px">${niceDate(day)} · ${where}</h3><p class="muted" style="font-size:.86rem">${what}</p>${hoursHtml}`;
    const w = weather && weather[day];
    $("#fc-weather").textContent = w ? `Weather that day: ${w.w_temp_c.toFixed(1)} °C, wind ${w.w_wind_ms.toFixed(1)} m/s, precipitation ${w.w_precip_mm.toFixed(1)} mm.` : "";
    document.querySelectorAll("#fc-days .btn").forEach((b) => b.classList.toggle("on", b.dataset.d === day));
  }

  /* --- day picker: the next 7 days as buttons, any later date in the calendar --- */
  const daysBox = $("#fc-days");
  daysBox.innerHTML = [1, 2, 3, 4, 5, 6, 7].map((k) => { const d = shiftDate(today, k); return `<button class="btn" data-d="${d}">${k === 1 ? "Tomorrow" : niceDate(d)}</button>`; }).join("");
  daysBox.addEventListener("click", (e) => { const b = e.target.closest("[data-d]"); if (b) { day = b.dataset.d; $("#fc-date").value = ""; render(); } });
  const dateIn = $("#fc-date");
  dateIn.min = shiftDate(today, 1); dateIn.max = shiftDate(today, 365);
  dateIn.addEventListener("change", () => { if (dateIn.value) { day = dateIn.value; render(); } });

  /* --- place picker: click on the map or use the browser's location (it never leaves the browser) --- */
  let marker = null, pmap = null;
  function setPlace(p) {
    place = p;
    if (pmap) { if (!marker) marker = new maplibregl.Marker({ color: "#f5a524" }).setLngLat([p.lon, p.lat]).addTo(pmap); else marker.setLngLat([p.lon, p.lat]); }
    render();
  }
  const nearName = (p) => { let best = null, d0 = Infinity; for (const s of data.stations) { const d = km(p, s); if (d < d0) { d0 = d; best = s; } } return d0 < 3 ? `near ${best.name}` : "your point"; };
  whenVisible($("#fc-map"), () => {
    if (!window.maplibregl) return;
    pmap = new maplibregl.Map({ container: "fc-map", style: "https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
      center: [CENTRE.lon, CENTRE.lat], zoom: 10.3, attributionControl: { compact: true }, cooperativeGestures: true });
    pmap.on("load", () => setPlace(place));
    pmap.on("click", (e) => { const p = { lat: e.lngLat.lat, lon: e.lngLat.lng }; setPlace({ ...p, label: nearName(p) }); });
  });
  $("#fc-locate").addEventListener("click", () => {
    const msg = $("#fc-loc-msg");
    if (!navigator.geolocation) { msg.textContent = "Your browser does not share a location."; return; }
    msg.textContent = "Asking the browser for your location...";
    navigator.geolocation.getCurrentPosition((pos) => {
      const p = { lat: pos.coords.latitude, lon: pos.coords.longitude };
      if (p.lon < BBOX.w || p.lon > BBOX.e || p.lat < BBOX.s || p.lat > BBOX.n) { msg.textContent = "You seem to be outside Almaty: click on the map instead."; return; }
      msg.textContent = "Location used only inside your browser.";
      setPlace({ ...p, label: "your location" });
      pmap && pmap.flyTo({ center: [p.lon, p.lat], zoom: 12 });
    }, () => { msg.textContent = "Location not available: click on the map instead."; }, { timeout: 10000 });
  });

  /* --- today's PM2.5: CAMS estimate by default, or your own value --- */
  whenVisible($("#chart-gauge"), () => {
    gauge = chart($("#chart-gauge"));
    gauge.setOption({ series: [{ type: "gauge", min: 0, max: 150, startAngle: 210, endAngle: -30, radius: "92%", center: ["50%", "58%"],
      axisLine: { lineStyle: { width: 16, color: [[0.1, "#34d399"], [0.233, "#facc15"], [0.367, "#fb923c"], [1, "#ef4444"]].map(([a, c]) => [a, c + "33"]) } },
      progress: { show: true, width: 16, roundCap: true }, pointer: { show: false }, axisTick: { show: false }, splitLine: { show: false },
      axisLabel: { color: "#6b7890", distance: 22, fontSize: 11 }, anchor: { show: false },
      title: { offsetCenter: [0, "34%"], color: "#9aa7bd", fontFamily: FONT, fontSize: 13 },
      detail: { valueAnimation: true, offsetCenter: [0, "-2%"], fontSize: 52, fontFamily: "Space Grotesk", fontWeight: 700, formatter: "{value}" },
      data: [{ value: 0, name: "µg/m³ forecast" }] }] });
    render();
  });
  const camsBtn = $("#fc-auto");
  function setCams(on) {
    useCams = on && !!cams; camsBtn.classList.toggle("on", useCams);
    camsBtn.textContent = useCams ? "✓ Using today's CAMS estimate" : "Use today's CAMS estimate";
    if (useCams) range.value = Math.round(cams.pm25_lag0);
    $("#fc-src").textContent = useCams ? "Today's PM2.5, CAMS estimate (scaled to the reference monitor)" : "Today's PM2.5, your choice (assumed similar over the past week)";
    $("#fc-cams").innerHTML = useCams
      ? `Past days from CAMS: yesterday ${cams.pm25_lag1.toFixed(0)}, the day before ${cams.pm25_lag2.toFixed(0)}, 7-day mean ${cams.pm25_roll7.toFixed(0)} µg/m³. CAMS is a model, not a sensor: it misses about a third of the winter smog (${C.by_season.heating.cams_mean} vs ${C.by_season.heating.airnow_mean} µg/m³ on average), so it is scaled ×${C.scale.heating} in winter and ×${C.scale["non-heating"]} in summer.`
      : "";
    render();
  }
  range.addEventListener("input", () => { if (useCams) setCams(false); render(); });
  camsBtn.addEventListener("click", () => setCams(true));
  (C ? liveCams(C.scale) : Promise.reject(new Error("no cams"))).then((v) => { cams = v; camsBtn.hidden = false; setCams(true); }).catch(() => { camsBtn.hidden = true; setCams(false); });
  const banner = $("#fc-banner");
  banner.textContent = "Loading the live weather forecast...";
  liveWeather().then((w) => {
    weather = w;
    banner.textContent = "Live weather forecast (Open-Meteo) and today's PM2.5 estimate (CAMS) are loaded automatically: just pick a day and a place.";
    render();
  }).catch(() => {
    banner.textContent = "Live weather is not available right now, so typical weather for the season is used. This is a scenario, not a live forecast.";
  });
  render();

  const P = data.predictions;
  whenVisible($("#chart-replay"), () => {
    chart($("#chart-replay")).setOption({
      grid: { left: 40, right: 10, top: 30, bottom: 60 }, tooltip: { ...tooltip, trigger: "axis", valueFormatter: (v) => `${v} µg/m³` },
      legend: { textStyle: { color: "#c9d2e1", fontFamily: FONT }, top: 0, itemWidth: 14 },
      xAxis: { type: "category", data: P.map((d) => d.date), ...axisStyle }, yAxis: { type: "value", ...axisStyle },
      dataZoom: [{ type: "inside", start: 0, end: 35 }, { type: "slider", start: 0, end: 35, height: 18, bottom: 8, borderColor: "transparent", backgroundColor: "rgba(255,255,255,.04)", fillerColor: "rgba(245,165,36,.2)", textStyle: { color: "#6b7890" } }],
      series: [
        { name: "actual", type: "line", data: P.map((d) => d.actual), symbol: "none", itemStyle: { color: "#e9eef6" }, lineStyle: { color: "#e9eef6", width: 1.6 } },
        { name: "model", type: "line", data: P.map((d) => d.model), symbol: "none", itemStyle: { color: "#f5a524" }, lineStyle: { color: "#f5a524", width: 2 }, areaStyle: { color: "rgba(245,165,36,.08)" } },
        { name: "tomorrow = today", type: "line", data: P.map((d) => d.persistence), symbol: "none", itemStyle: { color: "#6b7890" }, lineStyle: { color: "#6b7890", width: 1, type: "dashed" } },
      ],
    });
  });
  $("#fc-stats").innerHTML = [
    [`${M.model_mae}`, `µg/m³ average error (vs ${M.baseline_mae} for "tomorrow = today")`],
    [`${Math.round(M.skill * 100)}%`, "smaller error than the naive rule"],
    [`${Math.round(M.exceedance_accuracy_model * 100)}%`, "of days correctly called above / below 15 µg/m³"],
  ].map(([n, t]) => `<div class="card"><div class="n">${n}</div><div class="muted" style="font-size:.85rem">${t}</div></div>`).join("");
}

/* ---------- 10. methodology ---------- */
function method(R) {
  const D = R.data, C = R.cleaning, M = R.model;
  $("#method-text").innerHTML = `
    <h3>Data</h3><p>${D.n_rows_raw.toLocaleString("en")} hourly PM2.5 readings from ${D.n_stations_raw} stations (OpenAQ, via the Kaggle dataset <i>fichka/almaty-air-quality-history</i>, MIT licence), ${D.period_start} to ${D.period_end}, converted from UTC to Almaty time. Weather: Open-Meteo.</p>
    <h3>Cleaning</h3><p>Removed: empty values (${C["1. missing"].toLocaleString("en")}), stuck sensors repeating one value for 12+ hours (${C["3. flatline"].toLocaleString("en")}), zero readings (${C["4. zero/negative"].toLocaleString("en")}) and values above 500 µg/m³ (${C["5. too high"].toLocaleString("en")}). ${D.n_rows_clean.toLocaleString("en")} readings remain. A station-day needs 18+ hours; the city average needs 3+ stations.</p>
    <h3>Forecast model</h3><p>Gradient boosting (scikit-learn) for the AirNow reference monitor: trained on 2020-2024, tested once on ${M.n_test_days} days of 2025 (average error ${M.model_mae} µg/m³ vs ${M.baseline_mae} for "tomorrow = today"). The browser runs the exported trees; a test checks they predict exactly like scikit-learn.</p><h3>Your day, your place</h3><p>One model per horizon of 1 to 7 days (same features plus the weather of the target day); 2025 error grows from ${R.horizons.mae_model[0]} to about ${Math.max(...R.horizons.mae_model)} µg/m³ and stays below persistence and the normal level at every horizon. Beyond 7 days the site shows the normal level for that day of the year. For a place, the forecast is multiplied by a local factor: each station compared with the median of its own network on the same day (removes the offset between networks), interpolated between stations. Inputs come from the Open-Meteo weather forecast and the CAMS PM2.5 estimate.</p>
    <h3>Limitations</h3><ul><li>Before April 2024 there is only one station; 2021-2022 have large gaps.</li><li>The sensor networks are not calibrated against each other and disagree on the exact hour of the daily peak.</li><li>The model was trained with archived weather; with a real forecast it is a little less accurate.</li><li>The site has no live sensor data: today's PM2.5 comes from the CAMS model (Open-Meteo), scaled to the reference monitor. With these inputs the 2025 forecast error is ${R.cams ? R.cams.forecast_mae_cams_inputs : "higher"} instead of ${M.model_mae} µg/m³.</li><li>Historical data only; not medical advice.</li></ul>
    <h3>Guidelines & sources</h3><p>WHO global air quality guidelines (2021): PM2.5 24-hour mean 15 µg/m³, annual mean 5 µg/m³. Cigarette rule: Berkeley Earth. Base map © OpenStreetMap contributors © CARTO.</p>
    <h3>Team & tools</h3><p>SDS 311 group. Code, notebook and data pipeline: <a href="https://github.com/bakytbekasyl78-ux/almaty-pm25" target="_blank" rel="noopener">GitHub</a>. Built with the help of Claude (Anthropic) as a coding assistant.</p>`;
}

/* ---------- reveal + nav ---------- */
function chrome() {
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px" });
  document.querySelectorAll(".reveal").forEach((el) => io.observe(el));
  // fallback: whatever has scrolled into view is shown, even if the observer did not fire
  let queued = false;
  const sweep = () => {
    queued = false;
    document.querySelectorAll(".reveal:not(.in)").forEach((el) => { if (el.getBoundingClientRect().top < innerHeight) el.classList.add("in"); });
  };
  addEventListener("scroll", () => { if (!queued) { queued = true; setTimeout(sweep, 120); } }, { passive: true });
  setTimeout(sweep, 1200);
  const links = [...document.querySelectorAll(".nav a.l")];
  const sec = new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) links.forEach((l) => l.classList.toggle("active", l.getAttribute("href") === `#${e.target.id}`));
  }), { rootMargin: "-45% 0px -50% 0px" });
  document.querySelectorAll("section.block").forEach((s) => sec.observe(s));
}

/* ---------- background atmosphere: PM2.5 dust drifting behind the content ---------- */
function atmosphere() {
  const cv = $("#dust"), ctx = cv.getContext("2d"), atm = $(".atmos");
  let W = 0, H = 0, dpr = 1, parts = [];
  const resize = () => {
    dpr = Math.min(devicePixelRatio || 1, 2); W = innerWidth; H = innerHeight;
    cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const n = Math.round(Math.min(90, (W * H) / 16000));
    parts = Array.from({ length: n }, () => ({ x: Math.random() * W, y: Math.random() * H, r: 0.5 + Math.random() * 1.6,
      vx: 0.04 + Math.random() * 0.12, vy: -0.03 - Math.random() * 0.1, a: 0.08 + Math.random() * 0.22, ph: Math.random() * 6.28,
      warm: Math.random() < 0.35 }));
  };
  const draw = (t) => {
    ctx.clearRect(0, 0, W, H);
    for (const p of parts) {
      if (!reduced) { p.x += p.vx; p.y += p.vy + Math.sin(t / 2400 + p.ph) * 0.05; }
      if (p.x > W + 4) p.x = -4; if (p.y < -4) p.y = H + 4;
      const tw = reduced ? 1 : 0.65 + 0.35 * Math.sin(t / 900 + p.ph);
      ctx.fillStyle = p.warm ? `rgba(245,190,120,${p.a * tw})` : `rgba(200,215,235,${p.a * tw})`;
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283); ctx.fill();
    }
  };
  const loop = (t) => { draw(t); if (!reduced) requestAnimationFrame(loop); };
  resize(); addEventListener("resize", resize); requestAnimationFrame(loop);
  // the haze warms up through the winter-heavy middle of the page and cools down towards the end
  const warm = () => {
    const p = scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight);
    const k = 0.35 + 0.65 * Math.sin(Math.PI * Math.min(1, p * 1.15));   // 0 = cool, 1 = warm
    atm.querySelector(".b1").style.opacity = atm.querySelector(".b3").style.opacity = (0.3 + 0.7 * k).toFixed(3);
    atm.querySelector(".b2").style.opacity = (1 - 0.55 * k).toFixed(3);
  };
  addEventListener("scroll", warm, { passive: true }); warm();
}
atmosphere();

loadAll().then((data) => {
  // each section on its own: an error in one must not blank the rest of the page
  const parts = [hero, (d) => kpis(d.results), yearChart, calendarChart, mapSection, hoursSection, whySection, feelSection, forecastSection, (d) => method(d.results)];
  for (const f of parts) { try { f(data); } catch (e) { console.error(e); } }
  chrome(); // after the sections (they create .reveal cards), and always reached
}).catch((err) => { console.error(err); document.body.insertAdjacentHTML("afterbegin", `<p style="padding:20px;color:#fca5a5">Could not load the data (${err}).</p>`); });
