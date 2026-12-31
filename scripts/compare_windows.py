"""Validation V2: compare boxcar, Happ-Genzel and Gaussian windows.

Usage: python scripts/compare_windows.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np

from compare_spectra import EDGE_MARGIN_UM, expected_spectrum, relative_error
from prepare_fft_input import make_window, prepare_fft_input
from retrieve_spectrum import STEP_UM, retrieve_spectrum

DATA_DIR = Path("data/processed")
OUT_DIR = Path("outputs")

# name: (label, line style)
WINDOWS = {"boxcar": ("Boxcar", "k-"),
           "happ_genzel": ("Happ-Genzel", "r--"),
           "gaussian": ("Gaussian", "b-.")}


def line_shape(name, size, n_fft=2 ** 17):
    """How one infinitely sharp line looks after using this window."""
    shape = np.abs(np.fft.rfft(make_window(name, size), n_fft))
    offset = np.fft.rfftfreq(n_fft, d=STEP_UM) * 1e4       # 1/um -> 1/cm
    shape /= shape[0]
    fwhm = 2 * offset[np.argmax(shape < 0.5)]              # full width at half maximum
    return offset, shape, fwhm


def main():
    data = np.genfromtxt(DATA_DIR / "interferogram_ac.csv", delimiter=",", names=True)
    signal = data["current_ac_A"]

    OUT_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(7, 11))

    for name, (label, style) in WINDOWS.items():
        axes[0].plot(data["retardation_um"], make_window(name, signal.size),
                     style, label=label)

        offset, shape, fwhm = line_shape(name, signal.size)
        near = offset < 400
        axes[1].plot(offset[near], shape[near], style, label=label)

        wavenumber, spectrum = retrieve_spectrum(
            prepare_fft_input(signal, window_name=name))
        wavelength = 1 / wavenumber
        axes[2].plot(wavelength, spectrum * 1e3, style, linewidth=1, label=label)

        expected = expected_spectrum(wavenumber)
        inner = ((wavelength > 1.1 + EDGE_MARGIN_UM)
                 & (wavelength < 2.7 - EDGE_MARGIN_UM))
        print(f"{label:12s} line width {fwhm:6.1f} 1/cm, "
              f"error whole band {relative_error(spectrum, expected):.2f} %, "
              f"without edges {relative_error(spectrum[inner], expected[inner]):.2f} %")

    axes[0].set(title="Windows", xlabel="retardation (um)")
    axes[1].set(title="Shape of one sharp line", xlabel="distance from line (1/cm)")
    axes[2].set(title="Retrieved spectrum, zoom", xlabel="wavelength (um)",
                ylabel="A nm", xlim=(2.2, 2.7), ylim=(0.1, 0.245))
    for axis in axes:
        axis.legend()
    fig.tight_layout()
    fig.savefig(OUT_DIR / "validation_windows.png", dpi=150)


if __name__ == "__main__":
    main()
