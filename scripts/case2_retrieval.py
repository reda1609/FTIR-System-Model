"""Validation V6: retrieve the TS5 spectrum and its transmittance (slides 51 and 52).

Usage: python scripts/case2_retrieval.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np

from compare_spectra import expected_spectrum, load
from prepare_fft_input import prepare_fft_input
from retrieve_spectrum import retrieve_spectrum

DATA_DIR = Path("data/processed")
OUT_DIR = Path("outputs")

LAMBDA_PLOT = (1.15, 2.55)      # our choice: stays inside the measured TS5 data
PEAKS_UM = [1.447, 1.693, 2.11, 2.247, 2.375]     # strongest TS5 absorption peaks


def main():
    signal = load("case2_interferogram")["current_ac_A"]
    wavenumber, sample = retrieve_spectrum(prepare_fft_input(signal))
    wavelength = 1 / wavenumber

    # background = the spectrum retrieved without any sample (Stage 3, same settings)
    background = load("retrieved_spectrum")["spectrum_A_um"]
    transmittance = sample / background

    grid = load("grid")
    true_transmittance = np.interp(wavenumber, grid["wavenumber_per_um"],
                                   np.exp(-grid["ts5_absorbance"]))
    expected = expected_spectrum(wavenumber) * true_transmittance

    np.savetxt(DATA_DIR / "case2_retrieved.csv",
               np.column_stack([wavenumber, wavelength, sample, transmittance]),
               delimiter=",", comments="", fmt="%.10g",
               header="wavenumber_per_um,wavelength_um,spectrum_A_um,transmittance")

    OUT_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(2, 1, figsize=(8, 8), sharex=True)
    axes[0].plot(wavelength, expected * 1e3, "k--", linewidth=1,
                 label="Before the interferometer")
    axes[0].plot(wavelength, sample * 1e3, "r", linewidth=1, label="After the FFT")
    axes[0].set(title="TS5 spectrum (slide 51)", ylabel="A nm")
    axes[0].legend()
    axes[1].plot(wavelength, true_transmittance, "k--", linewidth=1, label="True TS5")
    axes[1].plot(wavelength, transmittance, "r", linewidth=1, label="Retrieved")
    axes[1].set(title="Transmittance (slide 52)", xlabel="wavelength (um)",
                xlim=LAMBDA_PLOT, ylim=(0, 1.05))
    axes[1].legend(loc="lower left")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "validation_case2_retrieval.png", dpi=150)

    print("lowest transmittance near each peak (true -> retrieved)")
    for peak in PEAKS_UM:
        near = np.abs(wavelength - peak) < 0.02
        print(f"  {peak:.3f} um: {true_transmittance[near].min():.2f} -> "
              f"{transmittance[near].min():.2f}")
    inside = (wavelength > LAMBDA_PLOT[0]) & (wavelength < LAMBDA_PLOT[1])
    rmse = np.sqrt(np.mean((transmittance - true_transmittance)[inside] ** 2))
    print(f"RMS error of transmittance: {rmse:.3f}")


if __name__ == "__main__":
    main()
