#!/usr/bin/env python3
"""Sprawdza pliki z assets/audio/ambient: długość, poziom, przester i szew pętli albo ciche końce.

    uv run --with numpy tools/forest/check_ambience.py
"""

import sys
import wave
from pathlib import Path

import numpy as np

FOLDER = Path(__file__).resolve().parents[2] / "assets/audio/ambient"
PEAK_LIMIT = 10 ** (-1 / 20)  # -1 dB
# Pojedyncze odgłosy i ich czas w sekundach; reszta plików to pętle.
ONE_SHOTS = {"night_wolf_howl": (5, 7), "night_wing_flap": (1.5, 3), "night_twig_snap": (1.5, 3), "night_owl_or_creak": (4, 7)}


def db(value):
    return 20 * np.log10(max(value, 1e-9))


failed = False
for path in sorted(FOLDER.glob("*.wav")):
    with wave.open(str(path)) as f:
        rate = f.getframerate()
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768
    seconds, peak, rms, clipped = x.size / rate, np.abs(x).max(), np.sqrt(np.mean(x**2)), int(np.sum(np.abs(x) >= 0.999))
    spectrum = np.abs(np.fft.rfft(x)) ** 2
    freq = np.fft.rfftfreq(x.size, 1 / rate)
    hiss, rumble = (spectrum[part].sum() / spectrum.sum() for part in (freq > 6000, freq < 80))
    blocks = np.sqrt(np.mean(x[: x.size // (rate // 10) * (rate // 10)].reshape(-1, rate // 10) ** 2, axis=1))
    ok = db(rms) > -50 and peak < PEAK_LIMIT and clipped == 0 and hiss < 0.02 and abs(x.mean()) < 0.002
    if path.stem in ONE_SHOTS:
        low, high = ONE_SHOTS[path.stem]
        # Zaczyna się i kończy w ciszy, więc start i koniec nie trzaskają.
        ends = max(np.abs(x[:8]).max(), np.abs(x[-64:]).max())
        ok &= low < seconds < high and ends < 0.01
        detail = f"końce {db(ends):.0f} dB"
    else:
        # Szew: skok między ostatnią a pierwszą próbką na tle zwykłych skoków w pliku.
        seam = abs(x[0] - x[-1]) / np.percentile(np.abs(np.diff(x)), 99.9)
        ok &= seconds > 10 and seam < 1
        detail = f"szew {seam:.2f}, przy szwie {db(blocks[-1]):.0f}/{db(blocks[0]):.0f} dB"
    failed |= not ok
    print(f"{'OK ' if ok else 'ZLE'} {path.name}: {seconds:.1f} s, szczyt {db(peak):.1f} dB, RMS {db(rms):.1f} dB, przester {clipped}, "
          f"poniżej 80 Hz {rumble:.2%}, powyżej 6 kHz {hiss:.3%}, {detail}")
sys.exit(failed)
