"""Music and sound design for the showcase video, mixed with FFmpeg and muxed onto the rendered picture.

Music and effects come from the HyperFrames media catalog (HeyGen music/sound library), resolved into
video/hf/.media/audio with `hyperframes media-use resolve` (see video/AUDIO.md). The film is cut to the music:
section changes at 8, 16, 32 (drums), 56 (drums again), 88.5 (break) and 96 s (final hit) carry the scene changes.

Each effect is placed so its measured peak lands one frame after the picture event (light before sound).
Run: .venv/bin/python video/mix.py video/out/draft_v2_720p30.silent.mp4 video/out/draft_v2_720p30.mp4 --fps 30
"""
import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
A = ROOT / "hf" / ".media" / "audio"
MUSIC = A / "bgm" / "bgm_002_ext2.wav"     # catalog track; after 56 s its drum section (from 32 s) plays again, cut on a bar
DUR = 104.0
# name: (file, measured peak offset in s, gain, trim end or None) — two takes of each sound, rotated
SFX = {
    "clickA": (A / "sfx" / "sfx_001.mp3", 0.105, 0.9, 0.17),   # first of a double click only
    "clickB": (A / "sfx" / "sfx_007.mp3", 0.071, 0.8, None),
    "whooshA": (A / "sfx" / "sfx_002.mp3", 0.524, 0.45, None),
    "whooshB": (A / "sfx" / "sfx_003.mp3", 0.329, 0.45, None),
    "popA": (A / "sfx" / "sfx_004.mp3", 0.034, 0.5, None),
    "popB": (A / "sfx" / "sfx_010.mp3", 0.029, 0.32, None),
}
# picture events (s) from stage/index.html: every effect has a cause on screen
EVENTS = [
    ("clickA", 10.0), ("popA", 13.6),                      # grab the slider; the worst-day plate
    ("whooshA", 17.3), ("popB", 21.6),                     # the browser leaves; "6.9x" plate
    ("whooshB", 24.7), ("whooshA", 31.55),                 # calendar arrives; whip-pan into the map
    ("popA", 40.9), ("clickB", 44.05),                     # stat plate; "3D columns"
    ("whooshB", 48.8), ("popB", 51.4),                     # map leaves; the best-hours chips light up
    ("popB", 58.05), ("popA", 60.05),                      # why: 2nd and 3rd bars (the 1st lands on the music's own hit at 56)
    ("whooshB", 63.3), ("clickA", 64.2), ("popB", 66.4),   # feel it: enters, grab, 2.1 lands
    ("whooshA", 69.8), ("clickB", 72.55), ("clickA", 76.05),   # forecast: enters, day, place
    ("whooshB", 77.0), ("popA", 78.0), ("popB", 82.6),     # close-up; plates
    ("whooshA", 86.6),                                     # the forecast recedes into the clearing air
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    frame = 1 / a.fps
    inputs, chains, labels = ["-i", str(MUSIC)], [], []
    chains.append(f"[0:a]atrim=0:{DUR},afade=t=in:st=0:d=0.05,afade=t=out:st={DUR - 1.4}:d=1.4,volume=0.9[m]")
    for i, (name, t) in enumerate(EVENTS, start=1):
        f, peak, gain, trim = SFX[name]
        inputs += ["-i", str(f)]
        start = max(0.0, t + frame - peak)
        tr = f"atrim=0:{trim},afade=t=out:st={trim - 0.04}:d=0.04," if trim else ""
        chains.append(f"[{i}:a]{tr}aresample=48000,volume={gain},adelay={int(start * 1000)}|{int(start * 1000)}[s{i}]")
        labels.append(f"[s{i}]")
    chains.append(f"[m]aresample=48000[mm];[mm]{''.join(labels)}amix=inputs={len(labels) + 1}:normalize=0:duration=first,"
                  f"loudnorm=I=-14:TP=-1.5:LRA=11,volume=-1dB,alimiter=limit=0.72:level=false:attack=1:release=60[out]")
    wav = Path(a.out).with_suffix(".mix.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(chains), "-map", "[out]",
                    "-ar", "48000", "-t", str(DUR), str(wav)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.video, "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)
    print("mixed ->", a.out)


if __name__ == "__main__":
    main()
