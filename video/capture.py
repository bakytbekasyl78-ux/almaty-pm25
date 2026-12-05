"""Capture real states of the live website for the showcase video (Playwright, headless Chromium).

Every image is a screenshot of the live site. Animated parts are captured under Playwright's virtual clock, which
advances the page's time (requestAnimationFrame, timers, performance.now) by exactly 1/30 s per frame, so the haze
canvas, the 3D map tilt and the forecast gauge come out as smooth 30 fps sequences. Section crops get a margin of
air around them. Control positions are written to video/capture/meta.json for the video's cursor.

Run: .venv/bin/python video/capture.py            (add --sections to re-capture only the sections)
"""
import datetime
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = json.loads((ROOT / "results.json").read_text())["site"]["url"] + "?video=3"
OUT = ROOT / "video" / "capture"
DSF = 2.0
PAD = 40               # CSS px of air around every section crop
FRAME_MS = 1000 / 30
meta = {"scale": DSF, "pad": PAD}


class Clock:
    """Virtual time: pause, then step exactly one video frame at a time."""
    def __init__(self, page):
        self.page, self.acc = page, 0.0

    def pause(self):
        self.page.clock.pause_at(self.page.evaluate("Date.now()") / 1000 + 0.5)

    def step(self, frames=1):
        self.acc += FRAME_MS * frames
        ms = int(self.acc)
        self.acc -= ms
        self.page.clock.run_for(ms)

    def resume(self):
        self.page.clock.resume()


def setv(page, sel, v):
    page.evaluate("([s, v]) => { const r = document.querySelector(s); r.value = v; r.dispatchEvent(new Event('input')); }", [sel, v])


def box(page, sel):
    return page.locator(sel).first.bounding_box()


def padded(page, sels, pad=PAD):
    bs = [box(page, s) for s in sels]
    x0, y0 = min(b["x"] for b in bs) - pad, min(b["y"] for b in bs) - pad
    x1, y1 = max(b["x"] + b["width"] for b in bs) + pad, max(b["y"] + b["height"] for b in bs) + pad
    vw, vh = page.viewport_size["width"], page.viewport_size["height"]
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(vw, x1), min(vh, y1)
    return {"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0}


def rel(b, clip):
    return {"x": b["x"] - clip["x"], "y": b["y"] - clip["y"], "w": b["width"], "h": b["height"]}


def shot(page, name, clip=None):
    page.screenshot(path=str(OUT / f"{name}.jpg"), type="jpeg", quality=90, clip=clip)
    return f"{name}.jpg"


def scroll_to(page, sel, offset=PAD + 20, wait=1600):
    page.evaluate("([s, o]) => { const e = document.querySelector(s); window.scrollTo(0, e.getBoundingClientRect().top + scrollY - o); }", [sel, offset])
    page.wait_for_timeout(wait)


def hero(b):
    page = b.new_page(viewport={"width": 1600, "height": 900}, device_scale_factor=DSF)
    page.clock.install(time=datetime.datetime(2026, 12, 5, 12, 0, 0))
    page.goto(URL, wait_until="networkidle")
    page.wait_for_timeout(2500)
    ck = Clock(page)
    # clean mountains without the page's text (opening and ending of the film)
    page.add_style_tag(content=".hero-content,.scroll-cue,.nav{opacity:0!important}")
    setv(page, "#sim-range", 12)
    page.wait_for_timeout(2500)
    ck.pause()
    meta["mtn"] = []
    for i in range(240):
        ck.step()
        meta["mtn"].append(shot(page, f"mtn_{i:03d}"))
    ck.resume()
    # the page as it is, then the slider dragged from a clean day to the worst day
    page.add_style_tag(content=".hero-content,.scroll-cue,.nav{opacity:1!important}")
    page.wait_for_timeout(1200)
    r = box(page, "#sim-range")
    meta["hero_range"] = {"x": r["x"], "y": r["y"], "w": r["width"], "h": r["height"],
                          "min": float(page.get_attribute("#sim-range", "min")), "max": float(page.evaluate("+document.querySelector('#sim-range').max"))}
    ck.pause()
    frames = []
    for i in range(60):                                   # 2 s before the grab
        ck.step()
        frames.append({"img": shot(page, f"hero_{len(frames):03d}"), "v": 12})
    n = 102                                               # 3.4 s drag
    for i in range(1, n + 1):
        k = i / n
        e = k * k * (3 - 2 * k)
        v = 12 + (229 - 12) * e
        setv(page, "#sim-range", v)
        ck.step()
        frames.append({"img": shot(page, f"hero_{len(frames):03d}"), "v": round(v, 1)})
    for i in range(78):                                   # 2.6 s settling on the worst day
        ck.step()
        frames.append({"img": shot(page, f"hero_{len(frames):03d}"), "v": 229})
    meta["hero"] = frames
    ck.resume()
    page.close()


def sections(b):
    page = b.new_page(viewport={"width": 1600, "height": 1200}, device_scale_factor=DSF)
    page.clock.install(time=datetime.datetime(2026, 12, 5, 12, 0, 0))
    page.goto(URL, wait_until="networkidle")
    page.wait_for_timeout(2500)
    page.add_style_tag(content=".nav{display:none!important}")
    ck = Clock(page)

    # KPIs: only the first two cards (the forecast one belongs to the forecast scene)
    scroll_to(page, "#kpis", 200, 2600)
    page.add_style_tag(content="#kpis .kpi:nth-child(n+3),.scroll-cue,.hero{visibility:hidden!important}")
    page.wait_for_timeout(300)
    meta["kpis"] = shot(page, "kpis", padded(page, ["#kpis .kpi:nth-child(1)", "#kpis .kpi:nth-child(2)"], 28))
    page.add_style_tag(content="#kpis .kpi:nth-child(n+3),.scroll-cue,.hero{visibility:visible!important}")
    scroll_to(page, "#year")
    meta["year"] = shot(page, "year", padded(page, ["#year .wrap"]))
    scroll_to(page, "#calendar")
    meta["calendar"] = shot(page, "calendar", padded(page, ["#calendar .card"]))

    # map: three telling months, then the switch to 3D columns at virtual 30 fps
    scroll_to(page, "#map-section .controls", PAD + 20, 3000)
    clip = padded(page, ["#map-section .controls", "#map-section .map-wrap"])
    meta["map_clip"] = {"w": clip["width"], "h": clip["height"]}
    labels = {}
    n_months = int(page.evaluate("+document.querySelector('#map-month').max")) + 1
    for i in range(n_months):
        setv(page, "#map-month", i)
        page.wait_for_timeout(250)
        labels[page.inner_text("#map-label")] = i
    meta["map_all"] = []
    for i in range(n_months):                             # every month, for the fast scroll
        setv(page, "#map-month", i)
        page.wait_for_timeout(900)
        meta["map_all"].append({"label": page.inner_text("#map-label"), "img": shot(page, f"mapall_{i:02d}", clip)})
    meta["map_months"] = []
    for lab in ["July 2024", "October 2024", "January 2025"]:
        setv(page, "#map-month", labels[lab])
        page.wait_for_timeout(1400)
        meta["map_months"].append({"label": lab, "img": shot(page, f"map_{lab.split()[0].lower()}", clip)})
    setv(page, "#map-month", n_months - 1)                # the 3D towers on the last month: the scroll ends there
    page.wait_for_timeout(1400)
    meta["map_btn3d"] = rel(box(page, "[data-mode=columns]"), clip)
    ck.pause()
    page.click("[data-mode=columns]")
    meta["map_3d"] = []
    for i in range(54):                                   # 1.8 s: the camera tilts, towers rise
        ck.step()
        page.wait_for_timeout(60)                         # let tiles paint
        meta["map_3d"].append(shot(page, f"map3d_{i:02d}", clip))
    ck.resume()
    page.click("[data-mode=surface]")
    page.wait_for_timeout(1500)

    # best hours
    scroll_to(page, "#hours")
    clip = padded(page, ["#hours .wrap"])
    meta["hours"] = shot(page, "hours", clip)
    meta["hours_chips"] = rel(box(page, "#hours-chips"), clip)
    meta["hours_clip"] = {"w": clip["width"], "h": clip["height"]}

    # why: SHAP chart plus the explanation cards; bar positions for the highlights
    scroll_to(page, "#why", PAD + 20, 2000)
    clip = padded(page, ["#why .wrap"])
    meta["why"] = shot(page, "why", clip)
    meta["why_clip"] = {"w": clip["width"], "h": clip["height"]}
    cb = box(page, "#chart-shap")
    bars = page.evaluate("""() => { const c = echarts.getInstanceByDom(document.querySelector('#chart-shap'));
        const labels = c.getOption().yAxis[0].data; return labels.map(l => ({label: l, y: c.convertToPixel({yAxisIndex: 0}, l)})); }""")
    meta["why_bars"] = [{"label": x["label"], "y": cb["y"] - clip["y"] + x["y"], "x0": cb["x"] - clip["x"], "x1": cb["x"] - clip["x"] + cb["width"]} for x in bars]

    # feel it: the slider from a summer day to the winter average
    scroll_to(page, "#feel .card")
    clip = padded(page, ["#feel .card"])
    meta["feel_clip"] = {"w": clip["width"], "h": clip["height"]}
    r = box(page, "#feel-range")
    meta["feel_range"] = {**rel(r, clip), "min": 0.0, "max": float(page.evaluate("+document.querySelector('#feel-range').max"))}
    meta["feel"] = []
    for i in range(46):
        k = i / 45
        v = 12.1 + (46.5 - 12.1) * k * k * (3 - 2 * k)
        setv(page, "#feel-range", v)
        page.wait_for_timeout(45)
        meta["feel"].append({"img": shot(page, f"feel_{i:02d}", clip), "v": round(v, 1)})

    # forecast: live data first (real time), then two clicks captured at virtual 30 fps
    scroll_to(page, "#forecast .planner", PAD + 20, 6000)
    clip = padded(page, ["#forecast .planner"])
    meta["fc_clip"] = {"w": clip["width"], "h": clip["height"]}
    meta["fc_initial"] = shot(page, "fc_initial", clip)
    meta["fc_day2"] = rel(box(page, "#fc-days .btn:nth-child(2)"), clip)
    meta["fc_gauge"] = rel(box(page, "#chart-gauge"), clip)
    meta["fc_result"] = rel(box(page, "#fc-result"), clip)
    meta["capture_date"] = page.evaluate("new Date(Date.now() + 5 * 3600e3).toISOString().slice(0, 10)")
    ck.pause()
    page.click("#fc-days .btn:nth-child(2)")
    meta["fc_after_day"] = []
    for i in range(36):
        ck.step()
        meta["fc_after_day"].append(shot(page, f"fcday_{i:02d}", clip))
    mp = box(page, "#fc-map")
    tx, ty = mp["x"] + mp["width"] * 0.30, mp["y"] + mp["height"] * 0.42
    meta["fc_mapclick"] = {"x": tx - clip["x"], "y": ty - clip["y"]}
    page.mouse.click(tx, ty)
    meta["fc_after_map"] = []
    for i in range(36):
        ck.step()
        page.wait_for_timeout(40)
        meta["fc_after_map"].append(shot(page, f"fcmap_{i:02d}", clip))
    ck.resume()
    meta["fc_result_text"] = page.inner_text("#fc-result")
    meta["fc_gauge_value"] = page.evaluate("echarts.getInstanceByDom(document.querySelector('#chart-gauge')).getOption().series[0].data[0].value")
    page.close()


def main():
    import sys
    only_sections = "--sections" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    if only_sections:                                     # keep the hero/mountain frames and their metadata
        old = json.loads((OUT / "meta.json").read_text())
        meta.update({k: old[k] for k in ("mtn", "hero", "hero_range")})
    for f in OUT.glob("*.jpg"):
        if not (only_sections and (f.name.startswith("mtn_") or f.name.startswith("hero_"))):
            f.unlink()
    with sync_playwright() as p:
        b = p.chromium.launch()
        sections(b)
        if not only_sections:
            hero(b)
        b.close()
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))
    print(f"captured {len(list(OUT.glob('*.jpg')))} images -> {OUT}")


if __name__ == "__main__":
    main()
