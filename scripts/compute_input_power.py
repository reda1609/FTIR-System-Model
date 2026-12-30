"""Stage 2, step 1: light source, throughput, input power and sample transmission.

Usage: python scripts/compute_input_power.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np

DATA_DIR = Path("data/processed")
OUT_DIR = Path("outputs")

# physical constants (SI units)
H = 6.62607015e-34      # Planck constant, J s
C = 2.99792458e8        # speed of light, m/s
K = 1.380649e-23        # Boltzmann constant, J/K

# values from the slides
TEMPERATURE_K = 2450
SOURCE_AREA_MM2 = 0.2
SOURCE_SOLID_ANGLE_SR = np.pi ** 2
MEMS_THROUGHPUT_MM2_SR = 0.01            # slide 11 (0.16 x 2 pi x 0.1^2, rounded)
FILTER_CENTER = 1 / 1.55                 # 1/um, slide 43
FILTER_WIDTH = 0.5e-3 / 1.55 ** 2        # 1/um, slide 43


def source_spectrum(wavenumber):
    """Planck spectrum in W um / (mm^2 sr) for wavenumber in 1/um."""
    x = wavenumber * 1e6                 # 1/um -> 1/m
    # the SI result has the same number as the slide units (the 1e6 factors cancel)
    return 2 * H * C ** 2 * x ** 3 / np.expm1(H * C * x / (K * TEMPERATURE_K))


def input_power(wavenumber):
    """Power entering the MEMS, in W um. The smaller throughput is the limit."""
    throughput = min(SOURCE_AREA_MM2 * SOURCE_SOLID_ANGLE_SR, MEMS_THROUGHPUT_MM2_SR)
    return throughput * source_spectrum(wavenumber)


def filter_transmission(wavenumber):
    """Lorentzian band pass filter (validation case 1)."""
    return FILTER_WIDTH ** 2 / (FILTER_WIDTH ** 2 + 4 * (wavenumber - FILTER_CENTER) ** 2)


def ts5_transmission(absorbance):
    """TS5 sample (validation case 2): slide 49 uses the natural logarithm."""
    return np.exp(-absorbance)


def main():
    grid = np.genfromtxt(DATA_DIR / "grid.csv", delimiter=",", names=True)
    wavenumber = grid["wavenumber_per_um"]

    power = input_power(wavenumber)
    np.savetxt(
        DATA_DIR / "input_power.csv",
        np.column_stack([wavenumber, power, filter_transmission(wavenumber),
                         ts5_transmission(grid["ts5_absorbance"])]),
        delimiter=",", comments="", fmt="%.10g",
        header="wavenumber_per_um,input_power_W_um,filter_transmission,ts5_transmission",
    )

    # same wavelength range as the plots on slides 9 and 13
    wavelength = np.linspace(0.5, 3.0, 1000)
    OUT_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(2, 1, figsize=(7, 7), sharex=True)
    axes[0].plot(wavelength, source_spectrum(1 / wavelength), "k")
    axes[0].set_title("Source spectrum (W um / mm^2 sr)")
    axes[1].plot(wavelength, input_power(1 / wavelength), "k")
    axes[1].set_title("Input power (W um)")
    axes[1].set_xlabel("wavelength (um)")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "stage2_input_power.png", dpi=150)

    peak = wavelength[np.argmax(source_spectrum(1 / wavelength))]
    print(f"source at 2 um: {source_spectrum(0.5):.4f}, peak at {peak:.2f} um")
    print(f"largest input power: {input_power(1 / wavelength).max():.5f} W um")


if __name__ == "__main__":
    main()
