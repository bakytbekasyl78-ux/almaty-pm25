"""The QR code on the slides must open the live website, also when scanned from the back of a room."""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import pytest

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "slides" / "assets"


@pytest.fixture(scope="module", autouse=True)
def made():
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "make_qr.py")], cwd=ROOT, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr[-2000:]


def site_url() -> str:
    return json.loads((ROOT / "results.json").read_text())["site"]["url"]


def decode(img) -> str:
    text, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
    return text


def test_files_exist():
    for name in ["qr_site.svg", "qr_site.png", "qr_card.png"]:
        assert (OUT / name).exists(), name


def test_png_decodes_to_the_site_url():
    assert decode(cv2.imread(str(OUT / "qr_site.png"))) == site_url()


def test_card_decodes_to_the_site_url():
    assert decode(cv2.imread(str(OUT / "qr_card.png"))) == site_url()


def test_still_readable_small_and_blurred():
    """Roughly what a phone sees from 2 m: the code only ~120 px wide and out of focus."""
    img = cv2.imread(str(OUT / "qr_site.png"))
    small = cv2.resize(img, (120, 120), interpolation=cv2.INTER_AREA)
    blurred = cv2.GaussianBlur(cv2.resize(small, (360, 360), interpolation=cv2.INTER_LINEAR), (5, 5), 0)
    assert decode(blurred) == site_url()
