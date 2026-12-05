"""Render the showcase video: stage/index.html is seeked frame by frame (renderAt(t)) and screenshotted -> MP4.

Frames are rendered by several browser processes in parallel (each takes a slice of the timeline), then encoded.
Draft:  .venv/bin/python video/render.py --w 1280 --fps 30 --workers 6 --crf 22 --out video/out/draft_v2_720p30.mp4
Final:  .venv/bin/python video/render.py --w 2560 --fps 60 --workers 6 --crf 16 --out video/out/final_1440p60.mp4
Stills: .venv/bin/python video/render.py --w 1280 --stills 5,12,40
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
DUR = 104.0
FRAMES = ROOT / "frames"


def open_stage(p, w):
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": w, "height": w * 9 // 16}, device_scale_factor=1)
    page.add_init_script(f"window.META = {(ROOT / 'capture' / 'meta.json').read_text()};")
    page.goto((ROOT / "stage" / "index.html").as_uri() + f"?w={w}")
    page.evaluate("window.ready")
    return b, page


def worker(w, fps, i0, i1):
    with sync_playwright() as p:
        b, page = open_stage(p, w)
        for i in range(i0, i1):
            page.evaluate(f"renderAt({i / fps})")
            page.screenshot(path=str(FRAMES / f"f{i:06d}.jpg"), type="jpeg", quality=94)
        b.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--w", type=int, default=1280)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--crf", type=int, default=22)
    ap.add_argument("--out", default=str(ROOT / "out" / "draft.mp4"))
    ap.add_argument("--stills", default="")
    ap.add_argument("--part", default="", help="internal: i0,i1 for a worker process")
    a = ap.parse_args()
    if a.part:
        i0, i1 = map(int, a.part.split(","))
        worker(a.w, a.fps, i0, i1)
        return
    if a.stills:
        (ROOT / "out").mkdir(exist_ok=True)
        with sync_playwright() as p:
            b, page = open_stage(p, a.w)
            for t in [float(x) for x in a.stills.split(",")]:
                page.evaluate(f"renderAt({t})")
                page.screenshot(path=str(ROOT / "out" / f"still_{t:05.1f}.png"))
            b.close()
        return
    shutil.rmtree(FRAMES, ignore_errors=True)
    FRAMES.mkdir()
    n = round(DUR * a.fps)
    cuts = [round(n * k / a.workers) for k in range(a.workers + 1)]
    procs = [subprocess.Popen([sys.executable, __file__, "--w", str(a.w), "--fps", str(a.fps), "--part", f"{cuts[k]},{cuts[k + 1]}"])
             for k in range(a.workers)]
    codes = [pr.wait() for pr in procs]
    assert all(c == 0 for c in codes), codes
    got = len(list(FRAMES.glob("f*.jpg")))
    assert got == n, f"{got} frames, expected {n}"
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", str(FRAMES / "f%06d.jpg"),
                    "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf), "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(out.with_suffix(".silent.mp4"))], check=True)
    print("video ->", out.with_suffix(".silent.mp4"), f"({n} frames)")


if __name__ == "__main__":
    main()
