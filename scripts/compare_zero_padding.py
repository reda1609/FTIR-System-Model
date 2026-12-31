"""Validation V1: compare the retrieved spectrum for different zero padding (slide 37).

Usage: python scripts/compare_zero_padding.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np

# reuse the functions from Stage 3
from prepare_fft_input import prepare_fft_input
from retrieve_spectrum import STEP_UM, retrieve_spectrum

DATA_DIR = Path("data/processed")
OUT_DIR = Path("outputs")


def main():
    data = np.genfromtxt(DATA_DIR / "interferogram_ac.csv", delimiter=",", names=True)
    signal = data["current_ac_A"]

    # (label, FFT length, line style); the first one adds no zeros
    cases = [("No zero padding", signal.size, "k-"),
             ("N = 512", 512, "r--"),
             ("N = 8192", 8192, "b-.")]

    OUT_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(2, 1, figsize=(7, 8))

    for label, n_fft, style in cases:
        wavenumber, spectrum = retrieve_spectrum(prepare_fft_input(signal, n_fft))
        for axis in axes:
            axis.plot(1 / wavenumber, spectrum * 1e3, style, linewidth=1, label=label)

        spacing = 1e4 / (n_fft * STEP_UM)      # 1/um -> 1/cm
        print(f"{label:16s} N = {n_fft:5d}: {wavenumber.size:5d} points in band, "
              f"spacing {spacing:.2f} 1/cm")

    axes[0].set(title="Whole band", ylabel="A nm")
    axes[0].legend()
    # same zoom as slide 37
    axes[1].set(title="Zoom on the peak (slide 37)", xlim=(2.29, 2.65),
                ylim=(0.196, 0.242), xlabel="wavelength (um)", ylabel="A nm")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "validation_zero_padding.png", dpi=150)


if __name__ == "__main__":
    main()
