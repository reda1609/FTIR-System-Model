"""Stage 1, step 1: read the three curves from the slide deck and save them as CSV.

Usage: python scripts/digitize_curves.py path/to/FTIR_Spectrometer_Model.pdf
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the figure without opening a window
import matplotlib.pyplot as plt
import numpy as np
import pymupdf

DPI = 300          # the pixel positions below are only valid at this DPI
DARKNESS = 180     # gray level below this counts as "curve" (0 = black, 255 = white)

# box: inner plot area (left, right, top, bottom), a few pixels inside the frame
# x_cal / y_cal: two known axis ticks, each written as (pixel, real value)
CURVES = {
    "visibility": dict(page=15, box=(353, 1312, 640, 1350),
                       x_cal=((587, 1.5), (1195, 2.5)), y_cal=((1359, 0.0), (631, 16.0)),
                       trace="middle", column="visibility_percent"),
    "responsivity": dict(page=15, box=(1798, 2756, 640, 1350),
                         x_cal=((2029.5, 1.5), (2637.5, 2.5)), y_cal=((1359, 0.0), (659, 1.2)),
                         trace="middle", column="responsivity_A_per_W"),
    "ts5_absorbance": dict(page=48, box=(1798, 2756, 552, 1268),
                           x_cal=((1851, 1.2), (2760, 2.6)), y_cal=((1272, 0.0), (591, 1.4)),
                           trace="top", column="absorbance"),
}


def render_gray(pdf, page_number):
    """Turn one PDF page into a 2-D array of gray levels."""
    pix = pdf[page_number - 1].get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)


def pixel_to_value(pixel, calibration):
    """Straight-line mapping from pixel position to axis value."""
    (p1, v1), (p2, v2) = calibration
    return v1 + (pixel - p1) * (v2 - v1) / (p2 - p1)


def digitize(image, box, x_cal, y_cal, trace, **_):
    left, right, top, bottom = box
    dark = image[top:bottom, left:right] < DARKNESS

    columns, runs = [], []
    for col in range(dark.shape[1]):
        rows = np.flatnonzero(dark[:, col])
        if rows.size:
            columns.append(col)
            runs.append(rows)

    if trace == "middle":   # smooth curves: centre of the drawn line
        y_pixels = np.array([np.median(r) for r in runs])
    else:                   # sharp peaks: upper edge, shifted by half the line width
        half_width = np.median([r.size for r in runs]) / 2
        tops = np.array([r[0] for r in runs])
        # the drawn line also makes every peak wider by half its thickness on each
        # side: undo this by taking the lowest point (largest pixel row) nearby
        k = int(round(half_width))
        padded = np.pad(tops, k, mode="edge")
        tops = np.array([padded[i:i + 2 * k + 1].max() for i in range(tops.size)])
        y_pixels = tops + half_width
        print(f"line half width: {half_width} pixels")

    wavelength = pixel_to_value(left + np.array(columns), x_cal)
    value = pixel_to_value(top + y_pixels, y_cal)
    return wavelength, value


def main(pdf_path):
    data_dir, out_dir = Path("data/raw"), Path("outputs")
    data_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(exist_ok=True)

    pdf = pymupdf.open(pdf_path)
    fig, axes = plt.subplots(3, 1, figsize=(8, 10))

    for axis, (name, spec) in zip(axes, CURVES.items()):
        wavelength, value = digitize(render_gray(pdf, spec["page"]), **spec)
        np.savetxt(data_dir / f"{name}.csv", np.column_stack([wavelength, value]),
                   delimiter=",", fmt="%.5f",
                   header=f"wavelength_um,{spec['column']}", comments="")
        axis.plot(wavelength, value, "k", linewidth=1)
        axis.set(title=name, xlabel="wavelength (um)", ylabel=spec["column"])
        print(f"{name}: {wavelength.size} points, "
              f"x {wavelength.min():.3f}-{wavelength.max():.3f}, "
              f"y {value.min():.3f}-{value.max():.3f}")

    fig.tight_layout()
    fig.savefig(out_dir / "stage1_digitized.png", dpi=150)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
