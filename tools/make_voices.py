#!/usr/bin/env python3
"""Turn raw/source.m4a into the disguised voice-over clips in voice/.

Run from the project root:
    python3 tools/make_voices.py

Needs ffmpeg/ffprobe on PATH, and the Python packages numpy, soundfile, pyworld.

raw/ and work/ are gitignored and must stay local: work/ holds the cut but
undisguised clips, voice/ gets only the final disguised, mastered mp3s. The
WORLD-vocoder intermediate (already disguised, not yet mastered) is written
to a throwaway temp directory outside the repo, never to work/.
"""
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pyworld as pw
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw" / "source.m4a"
WORK = ROOT / "work"
VOICE = ROOT / "voice"

# Speech segments found in raw/source.m4a via:
#   ffmpeg -i work/source.wav -af silencedetect=noise=-30dB:d=0.15 -f null -
# start/end are the tight speech boundaries (before padding/fades below).
SEGMENTS = [
    # (start, end, output_name, character, line)
    # The recording goes straight through the 6 base lines in order, then
    # the two optional extras (no retakes of any line exist in this take).
    (2.592, 3.375, "cop1", "police", "Oi nawathiyan!"),
    (4.397, 5.376, "cop2", "police", "Oi ohoma hitapan!"),
    (6.400, 7.768, "cop3", "police", "Panala yanna ba!"),
    (8.743, 9.874, "hit1", "owner", "Oi koheda yanne, OI!"),
    (11.042, 12.131, "see", "driver", "Ammata hudu!!"),
    (13.064, 13.979, "go", "driver", "Shape eke yamu!"),
    (15.954, 17.032, "wrong", "police", "Oi, wam paththen yanawa!"),
    (18.216, 19.022, "hit4", "owner", "Pissuda yako?!"),
]

# pitch ratio, formant ratio, speed ratio per character.
VOICES = {
    "police": dict(pitch=0.82, formant=0.87, speed=0.96),
    "owner": dict(pitch=1.12, formant=1.10, speed=1.05),
    "driver": dict(pitch=1.25, formant=1.17, speed=1.08),
}

PRE_PAD = 0.03  # seconds kept before the speech onset
POST_PAD = 0.12  # seconds kept after the speech ends
FADE_IN = 0.01
FADE_OUT = 0.03
INTONATION_COMPRESS = 0.8  # compress f0 movement around its median


def run(cmd):
    subprocess.run(cmd, check=True)


def to_mono_wav(src: Path, dst: Path, rate=44100):
    run([
        "ffmpeg", "-y", "-v", "error", "-i", str(src),
        "-ac", "1", "-ar", str(rate), "-map_metadata", "-1", str(dst),
    ])


def fade(clip: np.ndarray, fs: int, fade_in: float, fade_out: float) -> np.ndarray:
    clip = clip.copy()
    n_in = int(fade_in * fs)
    n_out = int(fade_out * fs)
    if n_in > 0:
        clip[:n_in] *= np.linspace(0, 1, n_in)
    if n_out > 0:
        clip[-n_out:] *= np.linspace(1, 0, n_out)
    return clip


def warp_envelope(sp: np.ndarray, ratio: float) -> np.ndarray:
    """Stretch or compress the spectral envelope along frequency to shift formants."""
    n_bins = sp.shape[1]
    bins = np.arange(n_bins)
    src = np.clip(bins / ratio, 0, n_bins - 1)
    warped = np.empty_like(sp)
    for i in range(sp.shape[0]):
        warped[i] = np.interp(src, bins, sp[i])
    return warped


def disguise(clip: np.ndarray, fs: int, pitch: float, formant: float) -> np.ndarray:
    x = clip.astype(np.float64)
    f0, t = pw.harvest(x, fs)
    sp = pw.cheaptrick(x, f0, t, fs)
    ap = pw.d4c(x, f0, t, fs)

    voiced = f0 > 0
    if voiced.any():
        median = np.median(f0[voiced])
        f0 = np.where(voiced, median + (f0 - median) * INTONATION_COMPRESS, f0)
    f0 = f0 * pitch

    sp = warp_envelope(sp, formant)

    return pw.synthesize(f0, sp, ap, fs)


def master(src: Path, dst_mp3: Path, speed: float):
    filters = (
        f"atempo={speed},"
        "highpass=f=120,"
        "acompressor=threshold=-18dB:ratio=3:attack=5:release=80,"
        "equalizer=f=2600:t=q:w=1.2:g=3,"
        "loudnorm=I=-13:TP=-1.5:LRA=11"
    )
    run([
        "ffmpeg", "-y", "-v", "error", "-i", str(src),
        "-af", filters,
        "-ac", "1", "-ar", "44100", "-b:a", "96k", "-map_metadata", "-1",
        "-id3v2_version", "0",
        str(dst_mp3),
    ])


def main():
    WORK.mkdir(exist_ok=True)
    VOICE.mkdir(exist_ok=True)

    source_wav = WORK / "source.wav"
    to_mono_wav(RAW, source_wav)
    full, fs = sf.read(str(source_wav))

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for start, end, name, character, line in SEGMENTS:
            s = max(0, start - PRE_PAD)
            e = end + POST_PAD
            clip = full[int(s * fs):int(e * fs)]
            clip = fade(clip, fs, FADE_IN, FADE_OUT)

            tight_wav = WORK / f"tight_{name}.wav"
            sf.write(str(tight_wav), clip, fs)

            voice = VOICES[character]
            disguised = disguise(clip, fs, voice["pitch"], voice["formant"])
            disguised_wav = tmp / f"{name}.wav"
            sf.write(str(disguised_wav), disguised, fs)

            master(disguised_wav, VOICE / f"{name}.mp3", voice["speed"])
            print(f"wrote voice/{name}.mp3  ({character}: {line})")


if __name__ == "__main__":
    main()
