# Audio sources (HyperFrames media catalog)

Resolved with `hyperframes media-use resolve` into `video/hf/.media/audio` (HyperFrames account, Free plan).

| Role | File | Catalog description | Provider |
|---|---|---|---|
| Music | bgm/bgm_002.wav (83 s), extended to bgm_002_ext.wav (99 s: 40-56 s repeated, cut on a beat) | dark mysterious cinematic ambient, building to hopeful and uplifting orchestral theme | heygen.audio.sounds (track 4db16c30711340d689e16e9facc5cfda) |
| Click | sfx/sfx_001.mp3 | sharp, quick double click (first click used) | heygen.audio.sounds |
| Whoosh A | sfx/sfx_002.mp3 | quick, airy synthesized whoosh | heygen.audio.sounds |
| Whoosh B | sfx/sfx_003.mp3 | brief synthetic sweeping whoosh | heygen.audio.sounds |
| Pop | sfx/sfx_004.mp3 | quick bright UI pop | heygen.audio.sounds |

Mix: `video/mix.py` (FFmpeg): music at 0.9, effects 3-6 dB over the bed, each effect's measured peak one frame after
its picture event, loudness normalised to -14 LUFS, true peak -1.5 dBTP.
| Click 2 | sfx/sfx_007.mp3 | very brief, sharp click | heygen.audio.sounds |
| Pop 2 | sfx/sfx_010.mp3 | very short digital blip (low gain) | heygen.audio.sounds |
