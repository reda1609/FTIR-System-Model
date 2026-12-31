"""Stage 3, step 3: FFT, scaling and cropping to the band of interest.

Usage: python scripts/retrieve_spectrum.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np

DATA_DIR = Path("data/processed")
OUT_DIR = Path("outputs")

STEP_UM = 0.5                              # retardation step (slide 27)
LAMBDA_MIN_UM, LAMBDA_MAX_UM = 1.1, 2.7    # band of interest (slide 27)


def retrieve_spectrum(fft_input, step_um=STEP_UM):
    """Return wavenumber (1/um) and spectrum (A um) inside the band."""
    # rfft keeps only the positive frequencies of a real signal
    magnitude = np.abs(np.fft.rfft(fft_input))
    wavenumber = np.fft.rfftfreq(fft_input.size, d=step_um)

    # step: turns the discrete sum into an integral
    # 2: adds back the half that sits at negative frequencies
    spectrum = 2 * step_um * magnitude

    band = (wavenumber >= 1 / LAMBDA_MAX_UM) & (wavenumber <= 1 / LAMBDA_MIN_UM)
    return wavenumber[band], spectrum[band]


def main():
    fft_input = np.loadtxt(DATA_DIR / "fft_input.csv", skiprows=1)

    wavenumber, spectrum = retrieve_spectrum(fft_input)
    wavelength = 1 / wavenumber

    np.savetxt(DATA_DIR / "retrieved_spectrum.csv",
               np.column_stack([wavenumber, wavelength, spectrum]),
               delimiter=",", comments="", fmt="%.10g",
               header="wavenumber_per_um,wavelength_um,spectrum_A_um")

    OUT_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(2, 1, figsize=(7, 7))
    axes[0].plot(wavenumber * 1e4, spectrum, "k", linewidth=1)   # 1/um -> 1/cm
    axes[0].set(title="Retrieved spectrum", xlabel="wavenumber (1/cm)",
                ylabel="A um")
    axes[1].plot(wavelength, spectrum * 1e3, "k", linewidth=1)   # A um -> A nm
    axes[1].set(title="Retrieved spectrum (slide 34)", xlabel="wavelength (um)",
                ylabel="A nm")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "stage3_retrieved.png", dpi=150)

    print(f"{spectrum.size} points in the band")
    print(f"maximum: {spectrum.max() * 1e3:.4f} A nm "
          f"at {wavelength[spectrum.argmax()]:.3f} um")


if __name__ == "__main__":
    main()
