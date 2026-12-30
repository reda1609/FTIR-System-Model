"""Stage 1, step 2: sort each curve, remove duplicate wavelengths, fix units.

Usage: python scripts/clean_curves.py
"""
from pathlib import Path

import numpy as np

RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/processed")

# file name: (new column name, factor applied to the values)
CURVES = {
    "visibility": ("visibility_fraction", 0.01),        # percent -> fraction
    "responsivity": ("responsivity_A_per_W", 1.0),
    "ts5_absorbance": ("absorbance", 1.0),
}


def clean(wavelength, value):
    """Return the curve sorted by wavelength, with one point per wavelength."""
    # np.unique sorts the wavelengths and tells us which group each row belongs to
    unique_wavelength, group = np.unique(wavelength, return_inverse=True)
    # average the values that share a wavelength
    mean_value = np.bincount(group, weights=value) / np.bincount(group)
    return unique_wavelength, mean_value


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for name, (column, factor) in CURVES.items():
        wavelength, value = np.loadtxt(RAW_DIR / f"{name}.csv", delimiter=",",
                                       skiprows=1, unpack=True)
        new_wavelength, new_value = clean(wavelength, value)
        new_value = new_value * factor

        np.savetxt(OUT_DIR / f"{name}.csv",
                   np.column_stack([new_wavelength, new_value]),
                   delimiter=",", fmt="%.6f",
                   header=f"wavelength_um,{column}", comments="")
        print(f"{name}: {wavelength.size} -> {new_wavelength.size} points, "
              f"values {new_value.min():.4f} to {new_value.max():.4f}")


if __name__ == "__main__":
    main()
