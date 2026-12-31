"""Validation V4: retrieve the band pass filter line (slides 45 and 46).

Usage: python scripts/case1_retrieval.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np

from case1_interferogram import STEP_UM
from prepare_fft_input import prepare_fft_input
from retrieve_spectrum import retrieve_spectrum

DATA_DIR = Path("data/processed")
OUT_DIR = Path("outputs")


def line_retrieval(signal, n_fft, window_name="boxcar"):
    """Wavelength (um) and |B| on the same scale as slides 45 and 46."""
    fft_input = prepare_fft_input(signal, n_fft, window_name)
    wavenumber, spectrum = retrieve_spectrum(fft_input, STEP_UM)
    # the slides show |FFT| / number of samples
    b = spectrum / (2 * STEP_UM * signal.size)
    # reverse, so that wavelength goes from small to large
    return (1 / wavenumber)[::-1], b[::-1]


def peak_and_width(wavelength, b):
    """Peak position (um) and full width at half maximum (nm)."""
    top = b.argmax()
    half = b[top] / 2
    left = right = top
    while b[left] > half:
        left -= 1
    while b[right] > half:
        right += 1
    # straight line between the two points around each half height crossing
    start = np.interp(half, [b[left], b[left + 1]], [wavelength[left], wavelength[left + 1]])
    end = np.interp(half, [b[right], b[right - 1]], [wavelength[right], wavelength[right - 1]])
    return wavelength[top], (end - start) * 1e3


def main():
    data = np.genfromtxt(DATA_DIR / "case1_interferogram.csv", delimiter=",", names=True)
    signal = data["current_ac_A"]

    # slide 45: zero padding, boxcar window
    padding = [("No zero padding", signal.size, "boxcar", "k-"),
               ("N = 8192", 8192, "boxcar", "r--"),
               ("N = 32768", 32768, "boxcar", "b-.")]
    # slide 46: windows, longest padding
    windows = [("Boxcar", 32768, "boxcar", "k-"),
               ("Happ-Genzel", 32768, "happ_genzel", "r--"),
               ("Gaussian", 32768, "gaussian", "b-.")]

    OUT_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(2, 1, figsize=(7, 8), sharex=True)

    for axis, cases, title in [(axes[0], padding, "Zero padding (slide 45)"),
                               (axes[1], windows, "Windows (slide 46)")]:
        print(title)
        for label, n_fft, window_name, style in cases:
            wavelength, b = line_retrieval(signal, n_fft, window_name)
            axis.plot(wavelength, b, style, linewidth=1, label=label)
            peak, width = peak_and_width(wavelength, b)
            print(f"  {label:16s} peak {peak:.4f} um, height {b.max():.2e}, "
                  f"width {width:.1f} nm")
        axis.set(title=title, ylabel="|B|", xlim=(1.5, 1.6))
        axis.legend()
    axes[1].set_xlabel("wavelength (um)")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "validation_case1_retrieval.png", dpi=150)


if __name__ == "__main__":
    main()
