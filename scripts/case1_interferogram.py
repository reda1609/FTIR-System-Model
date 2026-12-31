"""Validation V3: interferogram of the band pass filter case (slides 43 and 44).

Usage: python scripts/case1_interferogram.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np

from build_retardation_grid import retardation_grid
from compute_input_power import (FILTER_CENTER, FILTER_WIDTH, filter_transmission,
                                 input_power, source_spectrum)
from compute_interferogram import COUPLING_EFFICIENCY, interferogram
from remove_dc import remove_dc

DATA_DIR = Path("data/processed")
OUT_DIR = Path("outputs")

N_WAVENUMBERS = 50001     # our choice: the step is about 1/20 of the filter width
STEP_UM = 0.05            # retardation step for this case (slide 44)
CHUNK = 200               # retardation points computed at once, to save memory


def main():
    grid = np.genfromtxt(DATA_DIR / "grid.csv", delimiter=",", names=True)

    # a much finer wavenumber grid than before, because the filter is very narrow
    wavenumber = np.linspace(grid["wavenumber_per_um"][0],
                             grid["wavenumber_per_um"][-1], N_WAVENUMBERS)
    visibility = np.interp(wavenumber, grid["wavenumber_per_um"],
                           grid["visibility_fraction"])
    responsivity = np.interp(wavenumber, grid["wavenumber_per_um"],
                             grid["responsivity_A_per_W"])
    power = input_power(wavenumber) * filter_transmission(wavenumber)

    delta = retardation_grid(step_um=STEP_UM)
    current = np.concatenate([
        interferogram(wavenumber, power, visibility, responsivity,
                      delta[start:start + CHUNK])[0]
        for start in range(0, delta.size, CHUNK)
    ])
    ac, dc = remove_dc(current)

    np.savetxt(DATA_DIR / "case1_interferogram.csv", np.column_stack([delta, ac]),
               delimiter=",", comments="", fmt=["%.4f", "%.10e"],
               header="retardation_um,current_ac_A")

    # exact envelope of a narrow Lorentzian line, used as a check
    line_value = (COUPLING_EFFICIENCY * input_power(FILTER_CENTER)
                  * np.interp(FILTER_CENTER, wavenumber, visibility)
                  * np.interp(FILTER_CENTER, wavenumber, responsivity))
    envelope = (line_value * np.pi * FILTER_WIDTH / 2
                * np.exp(-np.pi * FILTER_WIDTH * np.abs(delta)))

    OUT_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(7, 10))
    wavelength = 1 / wavenumber
    axes[0].plot(wavelength, source_spectrum(wavenumber)
                 * filter_transmission(wavenumber), "k", linewidth=1)
    axes[0].set(title="Filtered source (slide 43)", xlabel="wavelength (um)",
                ylabel="W um / (mm^2 sr)")
    axes[1].plot(delta, ac * 1e9, "k", linewidth=0.3)
    axes[1].plot(delta, envelope * 1e9, "r--", label="exact envelope")
    axes[1].set(title="Interferogram (slide 44)", xlabel="retardation (um)",
                ylabel="nA")
    axes[1].legend(loc="upper right")
    axes[2].plot(delta, ac * 1e9, "k", linewidth=1)
    axes[2].set(title="Zoom: a single wave", xlabel="retardation (um)",
                ylabel="nA", xlim=(-5, 5))
    fig.tight_layout()
    fig.savefig(OUT_DIR / "validation_case1_interferogram.png", dpi=150)

    end = np.abs(ac[np.abs(delta) > 89]).max()
    print(f"{delta.size} retardation points, {wavenumber.size} wavenumbers")
    print(f"amplitude at zero: {ac[delta.size // 2] * 1e9:.2f} nA "
          f"(exact: {envelope.max() * 1e9:.2f} nA)")
    print(f"amplitude near 91 um: {end * 1e9:.2f} nA "
          f"(exact: {envelope[0] * 1e9:.2f} nA)")


if __name__ == "__main__":
    main()
