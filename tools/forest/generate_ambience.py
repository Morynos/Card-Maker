#!/usr/bin/env python3
"""Generuje dźwięki tła lasu: wiatr, ptaki w dzień i świerszcze w nocy.

Pętle nie mają szwu z samej konstrukcji: szum powstaje z widma (odwrotna FFT jest okresowa),
obwiednie mają całkowitą liczbę okresów w pętli, a dźwięki i pogłos zawijają się na jej początek.

    uv run --with numpy tools/forest/generate_ambience.py
"""

import wave
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "assets/audio/ambient"
RATE = 22050
rng = np.random.default_rng(4)


def shaped_noise(seconds, gain):
    """Szum o widmie `gain(częstotliwość)`, okresowy na całej długości, o RMS 1."""
    n = int(seconds * RATE)
    freq = np.fft.rfftfreq(n, 1 / RATE)
    spectrum = gain(np.maximum(freq, 1)) * np.exp(2j * np.pi * rng.random(freq.size))
    spectrum[freq < 25] = 0
    out = np.fft.irfft(spectrum, n)
    return out / np.sqrt(np.mean(out**2))


def band(low, high, slope=1.0):
    """Pasmo z łagodnymi zboczami; `slope` 0,5 to szum różowy, 1 brązowy."""
    return lambda f: f**-slope / np.sqrt(1 + (low / f) ** 4) / np.sqrt(1 + (f / high) ** 6)


def gusts(seconds, slowest, count, low, high):
    """Powolna obwiednia z kilku sinusów, każdy z całkowitą liczbą okresów w pętli."""
    t = np.arange(int(seconds * RATE)) / RATE
    wave_sum = np.zeros(t.size)
    for k in range(slowest, slowest + count):
        wave_sum += rng.uniform(0.5, 1) / k**0.5 * np.sin(2 * np.pi * (k * t / seconds + rng.random()))
    wave_sum = (wave_sum - wave_sum.min()) / np.ptp(wave_sum)
    return low + (high - low) * wave_sum**1.4


def add(track, start, sound):
    """Dokłada dźwięk od sekundy `start`; końcówka przechodzi na początek pętli."""
    np.add.at(track, (int(start * RATE) + np.arange(sound.size)) % track.size, sound)


def reverb(track, seconds, low, high):
    """Leśny pogłos: splot kołowy z gasnącym szumem."""
    n = track.size
    t = np.arange(n) / RATE
    tail = shaped_noise(n / RATE, band(low, high, 0.3)) * np.exp(-6.9 * t / seconds) * np.minimum(t / 0.012, 1)
    tail /= np.sqrt(np.sum(tail**2))
    return np.fft.irfft(np.fft.rfft(track) * np.fft.rfft(tail), n)


def write(name, track, peak):
    track = track - track.mean()
    track = track * peak / np.abs(track).max()
    data = np.round(track * 32767).astype("<i2")
    OUT.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(data.tobytes())


# ---------------------------------------------------------------- wiatr


def forest_wind(seconds=22):
    """Szum koron: niski podmuch, środek i szelest liści, każdy we własnym rytmie."""
    body = shaped_noise(seconds, band(90, 420, 0.8)) * gusts(seconds, 1, 4, 0.45, 1.0)
    crowns = shaped_noise(seconds, band(260, 1300, 0.6)) * gusts(seconds, 1, 6, 0.25, 1.0)
    leaves = shaped_noise(seconds, band(1100, 3000, 0.5)) * gusts(seconds, 2, 9, 0.05, 1.0)
    return 0.8 * body + 0.62 * crowns + 0.17 * leaves


# ---------------------------------------------------------------- ptaki


def whistle(points, seconds, vibrato=0.0, breath=0.05, harmonic=0.12):
    """Gwizd po krzywej wysokości `points` (Hz), z miękkim początkiem i końcem."""
    n = int(seconds * RATE)
    t = np.linspace(0, 1, n)
    at = np.linspace(0, 1, len(points))
    # Wygładzona krzywa: ptak nie skacze z nuty na nutę.
    pitch = np.interp(t, at, points)
    width = max(3, n // 8)
    kernel = np.hanning(width + 2)[1:-1]
    pitch = np.convolve(np.pad(pitch, width, mode="edge"), kernel / kernel.sum(), "same")[width:-width]
    pitch = pitch * (1 + vibrato * np.sin(2 * np.pi * rng.uniform(22, 30) * t * seconds + rng.random() * 6))
    phase = 2 * np.pi * np.cumsum(pitch) / RATE
    envelope = np.sin(np.pi * t**0.75) ** 1.3
    flutter = np.convolve(rng.normal(0, 1, n), np.ones(64) / 8, "same")
    tone = np.sin(phase) + harmonic * np.sin(2 * phase + 0.6) + 0.3 * harmonic * np.sin(3 * phase)
    return tone * envelope * (1 + breath * flutter)


def blackbird():
    """Kos: niski, fletowy motyw z kilku nut i cichym szczebiotem na końcu."""
    base = rng.uniform(1700, 2100)
    at, notes = 0.0, []
    for _ in range(rng.integers(3, 6)):
        length = rng.uniform(0.16, 0.34)
        a, b, c = base * rng.choice([0.84, 0.94, 1, 1.12, 1.26], 3)
        notes.append((at, whistle([a, b, b, c], length, 0.006), rng.uniform(0.7, 1)))
        at += length + rng.uniform(0.02, 0.09)
    for _ in range(rng.integers(2, 5)):
        top = rng.uniform(3300, 4200)
        notes.append((at, whistle([top, top * 0.86], 0.06, 0.02), 0.22))
        at += rng.uniform(0.07, 0.1)
    return notes


def tit():
    """Sikora: dwie nuty powtórzone kilka razy, coraz ciszej."""
    high, low = rng.uniform(3500, 3900), rng.uniform(2850, 3050)
    notes, at = [], 0.0
    for i in range(rng.integers(3, 5)):
        gain = 0.8 - 0.1 * i
        notes += [(at, whistle([high * 1.02, high, high * 0.98], 0.13), gain * 0.7), (at + 0.17, whistle([low, low * 0.99], 0.17), gain)]
        at += 0.43 + rng.uniform(-0.015, 0.015)
    return notes


def warbler():
    """Piecuszek: opadająca kaskada nut, która zwalnia i cichnie."""
    pitch, notes, at = rng.uniform(4300, 4700), [], 0.0
    for i in range(rng.integers(8, 12)):
        length = 0.07 + 0.008 * i
        notes.append((at, whistle([pitch * 1.07, pitch, pitch * 0.95], length, 0.01), 0.55 * np.sin(np.pi * (i + 1.5) / 13) + 0.15))
        at += length + 0.035 + 0.004 * i
        pitch *= rng.uniform(0.93, 0.965)
    return notes


def robin():
    """Rudzik: krótkie, perliste tryle z pauzami."""
    notes, at = [], 0.0
    for _ in range(rng.integers(2, 4)):
        center = rng.uniform(2700, 4300)
        for i in range(rng.integers(3, 6)):
            step = center * (1 + 0.09 * (-1) ** i)
            notes.append((at, whistle([step, step * 1.03, step], 0.07, 0.01), rng.uniform(0.35, 0.6)))
            at += 0.082
        at += rng.uniform(0.08, 0.2)
    return notes


def forest_birds_day(seconds=40):
    """Kilka ptaków w różnej odległości; między frazami zostaje cisza."""
    near, far = np.zeros(seconds * RATE), np.zeros(seconds * RATE)
    # (początek, ptak, odległość 0..1)
    score = [(1.2, blackbird, 0.35), (5.4, warbler, 0.7), (8.6, tit, 0.5), (12.6, blackbird, 0.8), (16.4, robin, 0.45),
             (19.0, warbler, 0.85), (22.4, blackbird, 0.3), (26.8, tit, 0.8), (29.6, robin, 0.7), (32.6, warbler, 0.5),
             (36.2, blackbird, 0.75)]
    for start, bird, distance in score:
        for at, sound, gain in bird():
            loud = gain * (1 - 0.72 * distance)
            add(near, start + at, sound * loud * (1 - distance))
            add(far, start + at, sound * loud)
    track = near + 0.95 * reverb(far, 1.5, 700, 3600)
    # Powietrze: ledwo słyszalny szum, żeby cisza między frazami nie była cyfrowa.
    return track + 0.012 * shaped_noise(seconds, band(300, 2500, 0.5)) * gusts(seconds, 1, 4, 0.5, 1)


# ---------------------------------------------------------------- noc


def cricket(track, pitch, pulses, every, gain, seconds):
    """Świerszcz: serie krótkich, miękkich impulsów w lekko nierównym rytmie."""
    count = int(round(seconds / every))
    for i in range(count):
        if rng.random() < 0.12:
            continue
        start = seconds * i / count + rng.normal(0, 0.02)
        swell = 0.75 + 0.25 * np.sin(2 * np.pi * i / count * 3 + pitch)
        for k in range(pulses):
            n = int(0.017 * RATE)
            t = np.arange(n) / RATE
            chirp = np.sin(2 * np.pi * pitch * (1 - 0.6 * t) * t + rng.random() * 6) * np.sin(np.pi * np.arange(n) / n) ** 2
            add(track, start + k * 0.027, chirp * gain * swell * (0.6 + 0.4 * (k + 1) / pulses))


def forest_night(seconds=26):
    """Świerszcze, daleka cykada i przytłumiony wiatr."""
    insects = np.zeros(seconds * RATE)
    cricket(insects, 4150, 3, 0.74, 0.42, seconds)
    cricket(insects, 3720, 4, 1.05, 0.26, seconds)
    cricket(insects, 4480, 3, 0.61, 0.12, seconds)
    insects = 0.6 * insects + 0.5 * reverb(insects, 0.9, 900, 4200)
    t = np.arange(insects.size) / RATE
    # Cykada: wąski szum z trzepotem 31 Hz, który powoli narasta i cichnie.
    cicada = shaped_noise(seconds, lambda f: np.exp(-(((f - 3300) / 260) ** 2)))
    cicada *= (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t)) * gusts(seconds, 1, 3, 0.0, 1.0)
    wind = shaped_noise(seconds, band(80, 330, 0.8)) * gusts(seconds, 1, 4, 0.4, 1.0)
    return insects + 0.022 * cicada + 0.13 * wind


if __name__ == "__main__":
    write("forest_wind", forest_wind(), 0.6)
    write("forest_birds_day", forest_birds_day(), 0.6)
    write("forest_night", forest_night(), 0.55)
