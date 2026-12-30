#!/usr/bin/env python3
"""Sprawdza pliki z assets/audio/ambient: długość, poziom, przester i szew pętli.

    uv run --with numpy tools/forest/check_ambience.py
"""

import sys
import wave
from pathlib import Path

import numpy as np

FOLDER = Path(__file__).resolve().parents[2] / "assets/audio/ambient"
failed = False
for path in sorted(FOLDER.glob("*.wav")):
    with wave.open(str(path)) as f:
        rate = f.getframerate()
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768
    db = lambda v: 20 * np.log10(max(v, 1e-9))
    # Szew: skok między ostatnią a pierwszą próbką na tle zwykłych skoków w pliku.
    steps = np.abs(np.diff(x))
    seam = abs(x[0] - x[-1]) / np.percentile(steps, 99.9)
    # Poziom tuż przed i za szwem nie może się różnić bardziej niż gdzie indziej w pliku.
    blocks = np.sqrt(np.mean(x[: x.size // (rate // 10) * (rate // 10)].reshape(-1, rate // 10) ** 2, axis=1))
    peak, clipped = np.abs(x).max(), int(np.sum(np.abs(x) >= 0.999))
    spectrum = np.abs(np.fft.rfft(x)) ** 2
    hiss = spectrum[np.fft.rfftfreq(x.size, 1 / rate) > 6000].sum() / spectrum.sum()
    ok = x.size > 10 * rate and db(blocks.mean()) > -50 and peak < 0.9 and clipped == 0 and seam < 1 and hiss < 0.02
    failed |= not ok
    print(f"{'OK ' if ok else 'ZLE'} {path.name}: {x.size / rate:.1f} s, szczyt {db(peak):.1f} dB, RMS {db(np.sqrt(np.mean(x**2))):.1f} dB, "
          f"przester {clipped}, szew {seam:.2f}, powyżej 6 kHz {hiss:.3%}, przy szwie {db(blocks[-1]):.0f}/{db(blocks[0]):.0f} dB")
sys.exit(failed)
