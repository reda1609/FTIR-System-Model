"""Validation V7: TS5 transmittance with different windows (slide 53).

Usage: python scripts/case2_windows.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np

from case2_retrieval import LAMBDA_PLOT, PEAKS_UM
from compare_spectra import load
from compare_windows import WINDOWS
from prepare_fft_input import prepare_fft_input
from retrieve_spectrum import retrieve_spectrum

OUT_DIR = Path("outputs")


def main():
    sample = load("case2_interferogram")["current_ac_A"]
    background = load("interferogram_ac")["current_ac_A"]

    OUT_DIR.mkdir(exist_ok=True)
    fig, axis = plt.subplots(figsize=(8, 5))

    print("lowest transmittance near peaks at", PEAKS_UM, "um")
    for name, (label, style) in WINDOWS.items():
        # sample and background must use the same window
        wavenumber, with_sample = retrieve_spectrum(
            prepare_fft_input(sample, window_name=name))
        _, without_sample = retrieve_spectrum(
            prepare_fft_input(background, window_name=name))
        transmittance = with_sample / without_sample
        wavelength = 1 / wavenumber

        axis.plot(wavelength, transmittance, style, linewidth=1, label=label)
        lows = [transmittance[np.abs(wavelength - p) < 0.02].min() for p in PEAKS_UM]
        print(f"  {label:12s}", "  ".join(f"{v:.2f}" for v in lows))

    axis.set(title="TS5 transmittance with different windows (slide 53)",
             xlabel="wavelength (um)", ylabel="transmittance",
             xlim=LAMBDA_PLOT, ylim=(0, 1.05))
    axis.legend(loc="lower left")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "validation_case2_windows.png", dpi=150)


if __name__ == "__main__":
    main()
