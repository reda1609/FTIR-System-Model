"""Stage 3, step 4: compare the retrieved spectrum with the input one (slide 35).

Usage: python scripts/compare_spectra.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np

DATA_DIR = Path("data/processed")
OUT_DIR = Path("outputs")

COUPLING_EFFICIENCY = 0.2     # slide 7
EDGE_MARGIN_UM = 0.05         # our choice: how much of each band edge to leave out


def load(name):
    return np.genfromtxt(DATA_DIR / f"{name}.csv", delimiter=",", names=True)


def relative_error(retrieved, expected):
    """Root mean square error as a percentage of the largest expected value."""
    return 100 * np.sqrt(np.mean((retrieved - expected) ** 2)) / expected.max()


def expected_spectrum(wavenumber):
    """What the interferometer "should" give back, at the requested wavenumbers."""
    grid = load("grid")
    power = load("input_power")["input_power_W_um"]
    spectrum = (COUPLING_EFFICIENCY * grid["responsivity_A_per_W"]
                * grid["visibility_fraction"] * power)
    return np.interp(wavenumber, grid["wavenumber_per_um"], spectrum)


def main():
    result = load("retrieved_spectrum")

    # read the expected spectrum at the same wavenumbers as the retrieved one
    expected = expected_spectrum(result["wavenumber_per_um"])
    retrieved = result["spectrum_A_um"]
    wavelength = result["wavelength_um"]

    inner = (wavelength > 1.1 + EDGE_MARGIN_UM) & (wavelength < 2.7 - EDGE_MARGIN_UM)
    print(f"error, whole band:    {relative_error(retrieved, expected):.2f} %")
    print(f"error, without edges: {relative_error(retrieved[inner], expected[inner]):.2f} %")

    OUT_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(2, 1, figsize=(7, 7), sharex=True)
    axes[0].plot(wavelength, expected * 1e3, "k--", label="Before the interferometer")
    axes[0].plot(wavelength, retrieved * 1e3, "r", linewidth=1, label="After the FFT")
    axes[0].set(title="Input and retrieved spectrum (slide 35)", ylabel="A nm")
    axes[0].legend()
    axes[1].plot(wavelength, (retrieved - expected) * 1e3, "k", linewidth=1)
    axes[1].set(title="Difference", xlabel="wavelength (um)", ylabel="A nm")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "stage3_comparison.png", dpi=150)


if __name__ == "__main__":
    main()
