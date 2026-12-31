"""Stage 3, step 2: apodization, zero padding and centering.

Usage: python scripts/prepare_fft_input.py
"""
from pathlib import Path

import numpy as np

DATA_DIR = Path("data/processed")

N_FFT = 8192      # total length after zero padding (slide 37)
# Gaussian width as a fraction of the maximum retardation. The slides give no value:
# this is our estimate from the peak heights on slide 46.
GAUSSIAN_SIGMA = 0.38


def make_window(name, size):
    """Apodization window from -max retardation to +max retardation."""
    x = np.linspace(-1, 1, size)            # delta / max retardation
    if name == "boxcar":
        return np.ones(size)
    if name == "happ_genzel":
        return 0.54 + 0.46 * np.cos(np.pi * x)
    if name == "gaussian":
        return np.exp(-x ** 2 / (2 * GAUSSIAN_SIGMA ** 2))
    raise ValueError(f"unknown window: {name}")


def prepare_fft_input(signal, n_fft=N_FFT, window_name="boxcar"):
    """Window the interferogram, pad it with zeros and put delta = 0 at index 0."""
    half = signal.size // 2                 # position of delta = 0

    # boxcar is the default (slide 29)
    window = make_window(window_name, signal.size)

    padded = np.zeros(n_fft)
    padded[:signal.size] = signal * window
    # shift left: delta >= 0 goes to the start, delta < 0 wraps to the end
    return np.roll(padded, -half)


def main():
    data = np.genfromtxt(DATA_DIR / "interferogram_ac.csv", delimiter=",", names=True)
    signal = data["current_ac_A"]

    prepared = prepare_fft_input(signal)

    np.savetxt(DATA_DIR / "fft_input.csv", prepared, fmt="%.10e",
               header="current_A", comments="")

    print(f"{signal.size} points padded to {prepared.size}")
    print(f"first value: {prepared[0] * 1e6:.2f} uA (the center burst)")


if __name__ == "__main__":
    main()
