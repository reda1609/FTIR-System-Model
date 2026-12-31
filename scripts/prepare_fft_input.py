"""Stage 3, step 2: apodization, zero padding and centering.

Usage: python scripts/prepare_fft_input.py
"""
from pathlib import Path

import numpy as np

DATA_DIR = Path("data/processed")

N_FFT = 8192      # total length after zero padding (slide 37)


def prepare_fft_input(signal, n_fft=N_FFT):
    """Window the interferogram, pad it with zeros and put delta = 0 at index 0."""
    half = signal.size // 2                 # position of delta = 0

    # boxcar window (slide 29): keep every measured point as it is
    window = np.ones(signal.size)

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
