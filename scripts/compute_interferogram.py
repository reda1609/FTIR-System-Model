"""Stage 2, step 3: compute the interferogram (no sample) and plot it.

Usage: python scripts/compute_interferogram.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np

DATA_DIR = Path("data/processed")
OUT_DIR = Path("outputs")

COUPLING_EFFICIENCY = 0.2     # slide 7


def load(name):
    return np.genfromtxt(DATA_DIR / f"{name}.csv", delimiter=",", names=True)


def interferogram(wavenumber, power, visibility, responsivity, delta):
    """Detector current (A) at each retardation, and its constant (DC) part."""
    # current per unit wavenumber without interference
    current_density = COUPLING_EFFICIENCY * responsivity * power
    # one row per retardation, one column per wavenumber
    cosine = np.cos(2 * np.pi * np.outer(delta, wavenumber))

    # integrate over wavenumber (slide 19)
    dc = np.trapezoid(current_density, wavenumber)
    ac = np.trapezoid(current_density * visibility * cosine, wavenumber, axis=1)
    return dc + ac, dc


def main():
    grid = load("grid")
    power = load("input_power")["input_power_W_um"]
    delta = load("retardation")["retardation_um"]

    current, dc = interferogram(grid["wavenumber_per_um"], power,
                                grid["visibility_fraction"],
                                grid["responsivity_A_per_W"], delta)

    np.savetxt(DATA_DIR / "interferogram.csv", np.column_stack([delta, current]),
               delimiter=",", comments="", fmt=["%.4f", "%.10e"],
               header="retardation_um,current_A")

    OUT_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(2, 1, figsize=(7, 7), sharex=True)
    axes[0].plot(delta, current * 1e3, "k", linewidth=1)
    axes[0].set(title="Interferogram (slide 19)", ylabel="current (mA)")
    axes[1].plot(delta, (current - dc) * 1e6, "k", linewidth=1)
    axes[1].set(title="DC removed (slide 30)", ylabel="current (uA)",
                xlabel="retardation (um)")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "stage2_interferogram.png", dpi=150)

    center = current[delta.size // 2]
    print(f"DC level: {dc * 1e3:.4f} mA")
    print(f"value at zero: {center * 1e3:.4f} mA")
    print(f"peak without DC: {(center - dc) * 1e6:.2f} uA, "
          f"minimum: {(current.min() - dc) * 1e6:.2f} uA")


if __name__ == "__main__":
    main()
