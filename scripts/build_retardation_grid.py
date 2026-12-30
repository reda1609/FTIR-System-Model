"""Stage 2, step 2: build the retardation grid (optical path differences).

Usage: python scripts/build_retardation_grid.py
"""
from pathlib import Path

import numpy as np

DATA_DIR = Path("data/processed")

# values from the slides
MAX_RETARDATION_UM = 91.0     # slide 30
STEP_UM = 0.5                 # slide 27


def retardation_grid(max_um=MAX_RETARDATION_UM, step_um=STEP_UM):
    """Symmetric grid from -max_um to +max_um that contains exactly zero."""
    half = int(round(max_um / step_um))      # number of steps on each side
    return np.arange(-half, half + 1) * step_um


def main():
    delta = retardation_grid()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    np.savetxt(DATA_DIR / "retardation.csv", delta, fmt="%.4f",
               header="retardation_um", comments="")

    print(f"{delta.size} points, {delta[0]} to {delta[-1]} um, step {STEP_UM} um")
    print(f"middle value: {delta[delta.size // 2]}")


if __name__ == "__main__":
    main()
