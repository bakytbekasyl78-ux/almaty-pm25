"""Background and image manifest for the deck (no website screenshots: the deck is about the notebook).

Run after slides/figures.py:  .venv/bin/python slides/prep_assets.py   -> slides/build/bg_grid.jpg + assets.json
"""
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "slides" / "build"
W, H = 1920, 1080


def main():
    B.mkdir(parents=True, exist_ok=True)
    # "lab notebook" background: deep ink with a faint dot grid
    img = np.zeros((H, W, 3), float)
    img[:] = (11, 16, 32)
    y, x = np.mgrid[0:H, 0:W]
    v = np.clip(1 - np.hypot((x - W * .85) / (W * .9), (y - H * .1) / (H * 1.2)), 0, 1) ** 2 * 10   # very soft light top right
    img += v[..., None] * np.array([1.0, .75, .35])
    step = 36
    dots = (x % step == 0) & (y % step == 0)
    img[dots] = img[dots] + 26
    Image.fromarray(np.clip(img, 0, 255).astype("uint8")).save(B / "bg_grid.jpg", quality=94)
    # poster frame for the video slide
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "2", "-i", str(ROOT / "slides" / "assets" / "site_video_1080p.mp4"),
                    "-frames:v", "1", str(B / "video_poster.jpg")], check=True)
    sizes = {}
    for f in sorted(B.glob("*")):
        if f.suffix.lower() in (".png", ".jpg"):
            with Image.open(f) as im:
                sizes[f.name] = list(im.size)
    with Image.open(ROOT / "slides" / "assets" / "qr_site.png") as im:
        sizes["qr_site.png"] = list(im.size)
    (B / "assets.json").write_text(json.dumps(sizes, indent=1))
    print(len(sizes), "images")


if __name__ == "__main__":
    main()
