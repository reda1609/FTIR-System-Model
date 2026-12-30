"""Stage 1, step 3: put all curves on one evenly spaced wavenumber grid.

Usage: python scripts/interpolate_curves.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np

DATA_DIR = Path("data/processed")
OUT_DIR = Path("outputs")

LAMBDA_MIN_UM, LAMBDA_MAX_UM = 1.1, 2.7   # spectrum of interest (slide 27)
N_POINTS = 5001                            # our choice, the slides give no value


def load(name):
    return np.loadtxt(DATA_DIR / f"{name}.csv", delimiter=",", skiprows=1, unpack=True)


def main():
    # evenly spaced in wavenumber (1/um), then converted back to wavelength
    wavenumber = np.linspace(1 / LAMBDA_MAX_UM, 1 / LAMBDA_MIN_UM, N_POINTS)
    wavelength = 1 / wavenumber

    # np.interp(where we want values, known x, known y)
    # outside the known range it repeats the first or last value
    visibility = np.interp(wavelength, *load("visibility"))
    responsivity = np.interp(wavelength, *load("responsivity"))

    ts5_wavelength, ts5_value = load("ts5_absorbance")
    absorbance = np.interp(wavelength, ts5_wavelength, ts5_value)
    # 1 = inside the digitized TS5 data, 0 = repeated end value
    ts5_measured = (wavelength >= ts5_wavelength[0]) & (wavelength <= ts5_wavelength[-1])

    np.savetxt(
        DATA_DIR / "grid.csv",
        np.column_stack([wavenumber, wavelength, visibility, responsivity,
                         absorbance, ts5_measured]),
        delimiter=",", comments="", fmt=["%.8f"] * 2 + ["%.6f"] * 3 + ["%d"],
        header="wavenumber_per_um,wavelength_um,visibility_fraction,"
               "responsivity_A_per_W,ts5_absorbance,ts5_measured",
    )

    OUT_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(8, 10), sharex=True)
    for axis, value, title in zip(axes, [visibility, responsivity, absorbance],
                                  ["visibility", "responsivity (A/W)", "TS5 absorbance"]):
        axis.plot(wavenumber, value, "k", linewidth=1)
        axis.set_title(title)
    axes[-1].set_xlabel("wavenumber (1/um)")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "stage1_grid.png", dpi=150)

    print(f"{N_POINTS} points, {wavenumber[0]:.6f} to {wavenumber[-1]:.6f} 1/um, "
          f"step {wavenumber[1] - wavenumber[0]:.8f} 1/um")
    print(f"TS5 points outside measured data: {(~ts5_measured).sum()}")


if __name__ == "__main__":
    main()
