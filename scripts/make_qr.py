"""QR code to the live website, for the slides and the video.

Reads the URL from results.json (site.url) so it can never point somewhere else, and writes to slides/assets/:
  qr_site.svg  vector, for the slides (sharp at any size)
  qr_site.png  1200 px, plain dark-on-white with the full quiet zone
  qr_card.png  the code on a card in the site's style, with the title and the address under it

Error correction level H (30% of the code can be damaged or covered and it still reads).
Dark modules on a light background: phone cameras read this reliably; inverted codes fail on some phones.
Run: python scripts/make_qr.py
"""
import json
from pathlib import Path

import segno
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "slides" / "assets"
DARK, LIGHT, BG, AMBER, MUTED = "#060a13", "#ffffff", "#060a13", "#f5a524", "#9aa7bd"


def font(size: int, bold: bool = False):
    """A system sans-serif if available, else Pillow's built-in font (keeps the script portable)."""
    names = (["Arial Bold.ttf", "Helvetica-Bold.ttf", "DejaVuSans-Bold.ttf"] if bold
             else ["Arial.ttf", "Helvetica.ttf", "DejaVuSans.ttf"])
    for folder in ["/System/Library/Fonts/Supplemental", "/System/Library/Fonts", "/Library/Fonts",
                   "/usr/share/fonts/truetype/dejavu", "C:/Windows/Fonts"]:
        for n in names:
            p = Path(folder) / n
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size=size)


def card(qr_png: Path, url: str, out: Path) -> None:
    W, H, pad = 1400, 1720, 110
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # soft amber glow behind the panel, like the haze on the site
    glow = Image.new("RGB", (W, H), BG)
    gd = ImageDraw.Draw(glow)
    for i in range(60, 0, -1):
        a = int(255 * (1 - i / 60) * 0.18)
        r = 520 + i * 9
        gd.ellipse([W / 2 - r, 820 - r, W / 2 + r, 820 + r], fill=(6 + a // 6, 10 + a // 9, 19))
    img = Image.blend(img, glow, 1.0)
    d = ImageDraw.Draw(img)
    d.text((pad, 95), "ALMATY AIR", font=font(46, True), fill=AMBER)
    d.text((pad, 160), "Scan to open the website", font=font(64, True), fill="#e9eef6")
    # white rounded panel with the code (quiet zone included in the code image)
    panel = [pad, 290, W - pad, 290 + (W - 2 * pad)]
    d.rounded_rectangle(panel, radius=48, fill=LIGHT)
    code = Image.open(qr_png).convert("RGB")
    side = panel[2] - panel[0] - 40
    code = code.resize((side, side), Image.NEAREST)
    img.paste(code, (panel[0] + 20, panel[1] + 20))
    short = url.replace("https://", "").rstrip("/")
    d.text((W / 2, panel[3] + 95), short, font=font(44), fill=MUTED, anchor="mm")
    d.text((W / 2, panel[3] + 165), "PM2.5 in Almaty · when, where, why · forecast for your day",
           font=font(36), fill="#6b7890", anchor="mm")
    img.save(out, optimize=True)


def main() -> None:
    url = json.loads((ROOT / "results.json").read_text())["site"]["url"]
    OUT.mkdir(parents=True, exist_ok=True)
    qr = segno.make(url, error="h", micro=False)
    qr.save(OUT / "qr_site.svg", scale=10, border=4, dark=DARK, light=LIGHT)
    n = qr.symbol_size(scale=1, border=4)[0]
    qr.save(OUT / "qr_site.png", scale=max(1, 1200 // n), border=4, dark=DARK, light=LIGHT)
    card(OUT / "qr_site.png", url, OUT / "qr_card.png")
    print(f"QR version {qr.version}-{qr.error} for {url} -> {OUT}")


if __name__ == "__main__":
    main()
