#!/usr/bin/env python3
"""Generuje assets/forest/fog.png: miękkie kłęby bez szwu dla nocnej mgły i brzegu winiety.

    uv run --with numpy --with pillow tools/forest/generate_fog.py
"""

from pathlib import Path

import numpy as np
from PIL import Image

SIZE = 256
rng = np.random.default_rng(7)
fx, fy = np.meshgrid(np.fft.rfftfreq(SIZE, 1 / SIZE), np.fft.fftfreq(SIZE, 1 / SIZE))
radius = np.hypot(fx, fy)
# Odwrotna FFT jest okresowa, więc tekstura powtarza się bez szwu.
gain = np.where(radius > 0, 1 / np.maximum(radius, 1) ** 1.9, 0) * np.exp(-((radius / 40) ** 2))
field = np.fft.irfft2(gain * np.exp(2j * np.pi * rng.random(radius.shape)), (SIZE, SIZE))
# Równy rozkład jasności: tyle samo mgły co prześwitów.
rank = field.ravel().argsort().argsort().reshape(field.shape) / (field.size - 1)
out = Path(__file__).resolve().parents[2] / "assets/forest/fog.png"
Image.fromarray(np.round(rank * 255).astype(np.uint8), "L").save(out, optimize=True)
