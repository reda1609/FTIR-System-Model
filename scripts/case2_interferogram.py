"""Validation V5: interferogram of the TS5 reference material (slides 48 to 50).

Usage: python scripts/case2_interferogram.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np

from compute_interferogram import interferogram, load
from remove_dc import remove_dc

DATA_DIR = Path("data/processed")
OUT_DIR = Path("outputs")


def main():
    grid = load("grid")
    table = load("input_power")
    wavenumber = grid["wavenumber_per_um"]
    delta = load("retardation")["retardation_um"]

    # light after the sample = input power x sample transmission
    power_before = table["input_power_W_um"]
    power_after = power_before * table["ts5_transmission"]

    current, _ = interferogram(wavenumber, power_after, grid["visibility_fraction"],
                               grid["responsivity_A_per_W"], delta)
    ac, dc = remove_dc(current)

    np.savetxt(DATA_DIR / "case2_interferogram.csv", np.column_stack([delta, ac]),
               delimiter=",", comments="", fmt=["%.4f", "%.10e"],
               header="retardation_um,current_ac_A")

    OUT_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(7, 10))
    wavelength = grid["wavelength_um"]
    axes[0].plot(wavelength, grid["ts5_absorbance"], "k", linewidth=1)
    axes[0].set(title="TS5 absorbance (slide 48)", xlim=(1.1, 2.6),
                xlabel="wavelength (um)")
    axes[1].plot(wavelength, power_before, "k--", linewidth=1, label="Before TS5")
    axes[1].plot(wavelength, power_after, "r", linewidth=1, label="After TS5")
    axes[1].set(title="Light through the sample (slide 49)", xlim=(1.1, 2.6),
                xlabel="wavelength (um)", ylabel="W um")
    axes[1].legend()
    axes[2].plot(delta, ac * 1e6, "k", linewidth=1)
    axes[2].set(title="Interferogram, DC removed (slide 50)",
                xlabel="retardation (um)", ylabel="uA")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "validation_case2_interferogram.png", dpi=150)

    print(f"DC level: {dc * 1e3:.4f} mA")
    print(f"peak without DC: {ac.max() * 1e6:.2f} uA, minimum: {ac.min() * 1e6:.2f} uA")


if __name__ == "__main__":
    main()
