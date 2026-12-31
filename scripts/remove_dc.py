"""Stage 3, step 1: remove the constant (DC) level from the interferogram.

Usage: python scripts/remove_dc.py
"""
from pathlib import Path

import numpy as np

DATA_DIR = Path("data/processed")


def remove_dc(current):
    """Subtract the average, using only the measured signal."""
    dc = current.mean()
    return current - dc, dc


def main():
    data = np.genfromtxt(DATA_DIR / "interferogram.csv", delimiter=",", names=True)
    delta = data["retardation_um"]

    ac, dc = remove_dc(data["current_A"])

    np.savetxt(DATA_DIR / "interferogram_ac.csv", np.column_stack([delta, ac]),
               delimiter=",", comments="", fmt=["%.4f", "%.10e"],
               header="retardation_um,current_ac_A")

    print(f"DC level removed: {dc * 1e3:.4f} mA")
    print(f"peak: {ac.max() * 1e6:.2f} uA, minimum: {ac.min() * 1e6:.2f} uA")


if __name__ == "__main__":
    main()
