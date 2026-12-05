"""The defence deck: right size, about the notebook (no website screenshots), numbers from results.json,
Morph transitions, the site video and the QR code where the plan puts them."""
import json
import re
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DECK = ROOT / "slides" / "SDS311_Almaty_PM25.pptx"
pytestmark = pytest.mark.skipif(not DECK.exists(), reason="deck not built (node slides/build_deck.js && python slides/finish_deck.py)")


def slides_xml():
    with zipfile.ZipFile(DECK) as z:
        names = sorted((n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)), key=lambda n: int(re.findall(r"\d+", n)[0]))
        return [z.read(n).decode("utf-8") for n in names], z.namelist()


def visible(xmls):
    return [x for x in xmls if 'show="0"' not in x[:600]]


def test_20_to_25_slides_plus_hidden_backup():
    xmls, _ = slides_xml()
    assert 20 <= len(visible(xmls)) <= 25
    assert len(xmls) - len(visible(xmls)) >= 3


def test_no_website_screenshots_in_the_deck():
    _, names = slides_xml()
    with zipfile.ZipFile(DECK) as z:
        media = [n for n in names if n.startswith("ppt/media/")]
        sizes = {n: z.getinfo(n).file_size for n in media}
    # the only website material allowed is the video (and its poster frame) on the video slide
    images = [n for n in media if n.lower().endswith((".png", ".jpg", ".jpeg"))]
    xmls, _ = slides_xml()
    names_in_slides = " ".join(re.findall(r'name="([^"]+)"', " ".join(xmls)))
    for banned in ["mtn", "map_3d", "map_surface", "forecast.jpg", "site_year", "site_calendar", "site_hours", "site_why", "smog_crop", "clean_crop"]:
        assert banned not in names_in_slides, banned
    assert any(n.endswith(".mp4") for n in media) and images and sizes


def test_video_slide_then_qr_slide_at_the_end():
    xmls = visible(slides_xml()[0])
    assert 'name="site_video"' in xmls[-2] and "playFrom(0.0)" in xmls[-2]   # plays by itself
    assert 'name="qr"' in xmls[-1]


def test_morph_transitions_and_click_animations():
    xmls = visible(slides_xml()[0])
    assert sum("p159:morph" in x for x in xmls) >= len(xmls) - 4
    assert sum('presetClass="entr"' in x for x in xmls) >= 15


def test_key_numbers_come_from_results():
    r = json.loads((ROOT / "results.json").read_text())
    text = " ".join(visible(slides_xml()[0]))
    for v in [f"{r['data']['n_rows_raw']:,}", f"{r['data']['n_rows_clean']:,}", f"{r['model']['model_mae']:.2f}", f"{r['model']['baseline_mae']:.2f}",
              f"{r['stations']['spread_ratio']}", f"{r['exceedance']['heating_mean']:.1f}", f"{r['stations']['north_south']['winter_2025']['spearman_lat']:.2f}"]:
        assert v in text, v


def test_every_slide_has_speaker_notes():
    with zipfile.ZipFile(DECK) as z:
        notes = [n for n in z.namelist() if re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", n)]
    assert len(notes) >= 25
