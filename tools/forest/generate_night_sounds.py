#!/usr/bin/env python3
"""Generuje dźwięki nocnego lasu: niepokojący podkład w pętli i pojedyncze odgłosy z ciemności.

Podkład nie ma szwu z tych samych powodów co w generate_ambience.py. Odgłosy są mono, zaczynają się
i kończą ciszą, a stronę, wysokość i odległość dobiera im dopiero gra.

    uv run --with numpy tools/forest/generate_night_sounds.py
"""

import numpy as np

from generate_ambience import RATE, add, band, gusts, reverb, shaped_noise, write

rng = np.random.default_rng(13)


def silence(seconds):
    return np.zeros(int(seconds * RATE))


def curve(points, n):
    """Gładka krzywa przez punkty (sekunda, wartość) na `n` próbek."""
    at, values = zip(*points)
    line = np.interp(np.arange(n) / RATE, at, values)
    width = int(0.09 * RATE)
    kernel = np.hanning(width + 2)[1:-1]
    return np.convolve(np.pad(line, width, mode="edge"), kernel / kernel.sum(), "same")[width:-width]


def drift(n, speed):
    """Powolne, niepowtarzalne wahanie o RMS 1: drżenie głosu i gardła."""
    freq = np.fft.rfftfreq(n, 1 / RATE)
    spectrum = np.exp(-((freq / speed) ** 2)) * np.exp(2j * np.pi * rng.random(freq.size))
    spectrum[0] = 0
    out = np.fft.irfft(spectrum, n)
    return out / np.sqrt(np.mean(out**2))


def far_away(dry, wet, tail, low, high, distance):
    """Miesza dźwięk z leśnym pogłosem; im dalej, tym mniej słychać sam dźwięk."""
    space = reverb(dry, tail, low, high)
    space *= np.sqrt(np.mean(dry**2) / np.mean(space**2))
    return (1 - distance) * dry + wet * space


def finish(sound, attack=0.004, release=0.35):
    """Miękki początek i koniec w zupełnej ciszy, więc odgłos nigdy nie trzaska."""
    n = sound.size
    t = np.arange(n) / RATE
    return (sound - sound.mean()) * np.minimum(t / attack, 1) * np.clip((n / RATE - t) / release, 0, 1) ** 1.5


# ---------------------------------------------------------------- podkład


def cricket(track, pitch, pulses, every, gain, seconds, rest):
    """Świerszcz: serie krótkich, miękkich impulsów; `rest` to część serii, w których milczy."""
    count = int(round(seconds / every))
    # Milczy całymi frazami, a nie pojedynczymi seriami, jak spłoszony.
    calls = np.sin(2 * np.pi * (np.arange(count) / count * 3 + rng.random())) + rng.normal(0, 0.35, count)
    for i in np.flatnonzero(calls > np.quantile(calls, rest)):
        start = seconds * i / count + rng.normal(0, 0.03)
        for k in range(pulses):
            n = int(0.018 * RATE)
            t = np.arange(n) / RATE
            chirp = np.sin(2 * np.pi * pitch * (1 - 0.6 * t) * t + rng.random() * 6) * np.sin(np.pi * np.arange(n) / n) ** 2
            add(track, start + k * 0.03, chirp * gain * (0.6 + 0.4 * (k + 1) / pulses))


def forest_night_eerie(seconds=36):
    """Przytłumiony wiatr, zawodzenie w gałęziach, cichy niski ton i rzadkie świerszcze."""
    narrow = lambda pitch, width: shaped_noise(seconds, lambda f: np.exp(-(((f - pitch) / width) ** 2)))
    wind = shaped_noise(seconds, band(140, 360, 0.7)) * gusts(seconds, 1, 4, 0.35, 1.0)
    crowns = shaped_noise(seconds, band(240, 800, 0.7)) * gusts(seconds, 2, 6, 0.05, 1.0)
    # Wiatr zawodzi na dwóch wysokościach, które się rozmijają: mała sekunda brzmi nieswojo.
    moan = narrow(392, 9) * gusts(seconds, 2, 4, 0.0, 1.0) + 0.7 * narrow(415, 8) * gusts(seconds, 1, 5, 0.0, 1.0)
    # Ton to wąskie pasma szumu, a nie czyste sinusy: powoli dudni, ale nie buczy. Najniższe pasmo jest
    # ponad tym, co mały głośnik telefonu zamienia w charczenie.
    drone = narrow(123, 1.6) + 0.8 * narrow(130.5, 1.6) + 0.55 * narrow(185, 2.0)
    insects = np.zeros(wind.size)
    cricket(insects, 3650, 3, 1.5, 0.30, seconds, 0.45)
    cricket(insects, 3980, 2, 2.4, 0.14, seconds, 0.4)
    insects = 0.35 * insects + 0.9 * reverb(insects, 1.3, 800, 3800)
    return 0.55 * wind + 0.28 * crowns + 0.12 * moan + 0.06 * drone * gusts(seconds, 1, 2, 0.5, 1.0) + 0.85 * insects


# ---------------------------------------------------------------- odgłosy


def night_wolf_howl():
    """Wycie: głos wspina się, długo stoi na jednej nucie, załamuje się i opada."""
    n = int(4.3 * RATE)
    t = np.arange(n) / RATE
    pitch = curve([(0, 270), (0.25, 330), (0.75, 505), (1.2, 540), (2.3, 528), (2.42, 478), (3.3, 452), (4.3, 300)], n)
    shake = np.clip((t - 0.9) / 1.5, 0, 1)
    pitch = pitch * (1 + 0.007 * shake * np.sin(2 * np.pi * 5.1 * t + 0.8 * drift(n, 1.5)) + 0.004 * drift(n, 4))
    phase = 2 * np.pi * np.cumsum(pitch) / RATE
    loud = curve([(0, 0), (0.12, 0.25), (0.8, 0.85), (1.6, 1), (2.6, 0.85), (3.4, 0.55), (4.1, 0.08), (4.3, 0)], n)
    # Gardło: wyższe składowe rosną z siłą głosu, więc cichy początek i koniec są czyste.
    voice = sum(gain * loud ** (0.5 * k) * np.sin(k * phase + k) for k, gain in ((1, 1), (2, 0.42), (3, 0.17), (4, 0.06), (5, 0.03)))
    breath = np.fft.irfft(np.fft.rfft(rng.normal(0, 1, n)) * band(500, 1100, 0.3)(np.maximum(np.fft.rfftfreq(n, 1 / RATE), 1)), n)
    voice = voice * (1 + 0.05 * drift(n, 9)) + 0.09 * breath / breath.std()
    track = silence(6.2)
    track[:n] = voice * loud
    return finish(far_away(track, 0.5, 2.3, 250, 1500, 0.3), 0.02, 1.1)


def rustle(seconds, density, low, high):
    """Szelest: gęsty deszcz drobnych, suchych ziaren szumu."""
    out = silence(seconds + 0.1)
    noise = shaped_noise(4, band(low, high, 0.2))
    for start in np.sort(rng.uniform(0, seconds, int(seconds * density))):
        n = int(rng.uniform(0.006, 0.03) * RATE)
        at = rng.integers(noise.size - n)
        i = int(start * RATE)
        out[i : i + n] += noise[at : at + n] * np.hanning(n) * rng.uniform(0.15, 1) ** 2
    return out


def night_wing_flap():
    """Ptak zrywa się tuż obok: mocne machnięcia, które przyspieszają, cichną i głuchną."""
    dry = silence(2.1)
    near = shaped_noise(4, band(260, 1900, 0.35))
    far = shaped_noise(4, band(200, 700, 0.5))
    at = 0.06
    for i in range(15):
        away = i / 14
        for shift, length, gain in ((0.0, 0.085, 1.0), (0.055, 0.045, 0.32)):
            # Uderzenie skrzydła w dół i cichszy powrót w górę.
            n = int(length * (1 - 0.2 * away) * RATE)
            x = np.arange(n) / n
            start = rng.integers(near.size - n)
            beat = ((1 - away) * near[start : start + n] + 0.9 * away * far[start : start + n]) * np.minimum(x / 0.14, 1) * (1 - x) ** 1.6
            j = int((at + shift) * RATE)
            dry[j : j + n] += beat * gain * (1 - away) ** 1.25 * rng.uniform(0.85, 1.1) * (0.7 if i == 0 else 1)
        at += 0.125 - 0.035 * min(i / 6, 1) + rng.normal(0, 0.003)
    leaves = rustle(0.55, 190, 1200, 3600) * np.linspace(1, 0, int(0.65 * RATE)) ** 1.5
    dry[: leaves.size] += 0.22 * leaves
    return finish(far_away(dry, 0.22, 0.8, 300, 1800, 0.1))


def night_twig_snap():
    """Coś nadepnęło na gałąź: suchy trzask, drugi cichszy i szelest krzaków."""
    dry = silence(2.5)
    cracks = [(0.05, 1.0), (0.062, 0.55), (0.081, 0.8), (0.118, 0.3), (0.43, 0.34), (0.447, 0.2)]
    for start, gain in cracks:
        n = int(0.07 * RATE)
        t = np.arange(n) / RATE
        # Drewno: krótkie rezonanse o nieharmonicznych wysokościach i kapka szumu na samym pęknięciu.
        wood = sum(
            g * np.exp(-t / decay) * np.sin(2 * np.pi * pitch * rng.uniform(0.92, 1.08) * t + rng.random())
            for pitch, decay, g in ((640, 0.013, 0.8), (1130, 0.009, 1.0), (1870, 0.006, 0.7), (2900, 0.0035, 0.4))
        )
        split = shaped_noise(0.5, band(700, 4200, 0.1))[:n] * np.exp(-t / 0.0035)
        i = int(start * RATE)
        dry[i : i + n] += gain * (wood + 0.7 * split) * np.minimum(t / 0.0006, 1)
    for start, seconds, gain in ((0.2, 0.5, 0.17), (0.75, 0.9, 0.12), (1.5, 0.45, 0.06)):
        step = rustle(seconds, 150, 900, 3400)
        step *= np.sin(np.pi * np.linspace(0, 1, step.size)) ** 0.8
        i = int(start * RATE)
        dry[i : i + step.size] += gain * step
    return finish(far_away(dry, 0.2, 0.7, 400, 2600, 0.05), 0.002)


def night_owl_or_creak():
    """Puszczyk: długie „huu”, cisza, ciche „hu” i drżące, opadające zawołanie."""

    def hoot(points, seconds, tremble):
        n = int(seconds * RATE)
        t = np.arange(n) / RATE
        phase = 2 * np.pi * np.cumsum(curve(points, n) * (1 + 0.003 * drift(n, 5))) / RATE
        shape = np.minimum(t / 0.07, 1) ** 1.5 * np.minimum((seconds - t) / 0.16, 1) ** 1.5
        # Drżenie słabnie, aż zostaje czysta, przeciągnięta nuta.
        flutter = 1 - tremble * np.clip(1 - t / (0.65 * seconds), 0, 1) ** 0.5 * (0.5 + 0.5 * np.cos(2 * np.pi * 11.5 * t))
        return (np.sin(phase) + 0.13 * np.sin(2 * phase + 1) + 0.05 * np.sin(3 * phase)) * shape * flutter

    dry = silence(6.0)
    for start, gain, sound in (
        (0.05, 0.85, hoot([(0, 690), (0.2, 770), (0.75, 730)], 0.75, 0.0)),
        (2.35, 0.35, hoot([(0, 700), (0.16, 720)], 0.2, 0.0)),
        (2.85, 1.0, hoot([(0, 740), (0.5, 800), (1.1, 770), (1.7, 690)], 1.7, 0.85)),
    ):
        i = int(start * RATE)
        dry[i : i + sound.size] += gain * sound
    return finish(far_away(dry, 0.6, 1.9, 400, 1700, 0.4), 0.02, 0.9)


if __name__ == "__main__":
    write("forest_night_eerie", forest_night_eerie(), 0.55)
    write("night_wolf_howl", night_wolf_howl(), 0.65)
    write("night_wing_flap", night_wing_flap(), 0.7)
    write("night_twig_snap", night_twig_snap(), 0.75)
    write("night_owl_or_creak", night_owl_or_creak(), 0.6)
