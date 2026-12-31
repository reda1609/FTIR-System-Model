# FTIR Spectrometer Model

A Python version of an ideal FTIR spectrometer model, following the NeoSpectra slide deck
"FTIR Spectrometer Model" (Mohamed Badr, January 2020). We use the values given in the slides.

## Progress

- [x] **Stage 1: Data preparation**
  - [x] Digitize the visibility, responsivity and TS5 curves
  - [x] Sort, remove duplicates, convert visibility to a fraction
  - [x] Interpolate onto an evenly spaced wavenumber grid
- [x] **Stage 2: Forward model** (spectrum to interferogram)
  - [x] Source spectrum, throughput, input power and sample transmission
  - [x] Retardation grid
  - [x] Interferogram
- [x] **Stage 3: Retrieval** (interferogram to spectrum)
  - [x] Remove the DC level
  - [x] Apodization, zero padding and centering
  - [x] FFT, scaling and cropping to the band
  - [x] Compare with the input spectrum
- [x] Validation cases

## Setup

```bash
pip install -r requirements.txt
```

Put `FTIR_Spectrometer_Model.pdf` in the repo root. PDFs are ignored by git.

`data/` and `outputs/` are not committed. The scripts below generate them from the PDF.

## Run

Generate all data files and figures with one command:

```bash
python run_all.py
```

If the PDF is somewhere else, pass its path: `python run_all.py path/to/slides.pdf`.

### Run one step at a time

From the repo root, in this order:

```bash
python scripts/digitize_curves.py FTIR_Spectrometer_Model.pdf
python scripts/clean_curves.py
python scripts/interpolate_curves.py
python scripts/compute_input_power.py
python scripts/build_retardation_grid.py
python scripts/compute_interferogram.py
python scripts/remove_dc.py
python scripts/prepare_fft_input.py
python scripts/retrieve_spectrum.py
python scripts/compare_spectra.py
python scripts/compare_zero_padding.py
python scripts/compare_windows.py
python scripts/case1_interferogram.py
python scripts/case1_retrieval.py
python scripts/case2_interferogram.py
python scripts/case2_retrieval.py
python scripts/case2_windows.py
```

## Stage 1: Data preparation

| Step | Script | Input | Output |
|---|---|---|---|
| 1. Digitize | `digitize_curves.py` | Slides 15 and 48 | `data/raw/*.csv`, `outputs/stage1_digitized.png` |
| 2. Clean | `clean_curves.py` | `data/raw/` | `data/processed/{visibility,responsivity,ts5_absorbance}.csv` |
| 3. Interpolate | `interpolate_curves.py` | `data/processed/` | `data/processed/grid.csv`, `outputs/stage1_grid.png` |

### Columns of `grid.csv`

| Column | Meaning |
|---|---|
| `wavenumber_per_um` | Evenly spaced wavenumber, 1/um |
| `wavelength_um` | 1 / wavenumber |
| `visibility_fraction` | Interference visibility, 0 to 1 |
| `responsivity_A_per_W` | Detector responsivity |
| `ts5_absorbance` | TS5 absorbance, used as `T = exp(-A)` |
| `ts5_measured` | 1 inside the digitized TS5 range, 0 outside it |

The grid covers 1.1 to 2.7 um with 5001 points (step about 1.08 cm^-1).

## Stage 2: Forward model

| Step | Script | Input | Output |
|---|---|---|---|
| 1. Input power | `compute_input_power.py` | `data/processed/grid.csv` | `data/processed/input_power.csv`, `outputs/stage2_input_power.png` |
| 2. Retardation grid | `build_retardation_grid.py` | Slide values | `data/processed/retardation.csv` |
| 3. Interferogram | `compute_interferogram.py` | `grid.csv`, `input_power.csv`, `retardation.csv` | `data/processed/interferogram.csv`, `outputs/stage2_interferogram.png` |

- Source: Planck spectrum at 2450 K.
- Throughput: 0.01 mm^2 sr (slide value, limited by the MEMS).
- Input power: throughput x source spectrum.
- Transmission: Lorentzian filter (case 1) and `exp(-A)` for TS5 (case 2).
- Retardation: -91 to +91 um in 0.5 um steps, 365 points.
- Coupling efficiency: 0.2.

### Result (no sample) compared with the slides

| Quantity | This code | Slides 19 and 30 |
|---|---|---|
| DC level | 0.651 mA | about 0.647 mA |
| Value at zero retardation | 0.704 mA | about 0.70 mA |
| Peak without DC | 53 uA | about 52 uA |

## Stage 3: Retrieval

| Step | Script | Input | Output |
|---|---|---|---|
| 1. Remove DC | `remove_dc.py` | `data/processed/interferogram.csv` | `data/processed/interferogram_ac.csv` |
| 2. Window, pad, center | `prepare_fft_input.py` | `data/processed/interferogram_ac.csv` | `data/processed/fft_input.csv` |
| 3. FFT | `retrieve_spectrum.py` | `data/processed/fft_input.csv` | `data/processed/retrieved_spectrum.csv`, `outputs/stage3_retrieved.png` |
| 4. Compare | `compare_spectra.py` | `grid.csv`, `input_power.csv`, `retrieved_spectrum.csv` | `outputs/stage3_comparison.png` |

The DC level is the average of the measured signal.

- Window: boxcar (slide 29).
- Zero padding: 365 to 8192 points.
- Centering: zero retardation is moved to index 0.
- Scaling: `2 * step * |FFT|`, giving A um.
- The retrieved spectrum includes efficiency, responsivity and visibility, so it is a current
  per unit wavenumber. Slide 34 labels it W nm; the units are A nm.
- Slide 33 divides the FFT by the 365 samples instead, so its vertical scale is different.

### Retrieval error (no sample)

RMS difference as a percentage of the largest input value:

| Range | Error |
|---|---|
| Whole band (1.1 to 2.7 um) | 0.83 % |
| 1.15 to 2.65 um | 0.31 % |

The largest differences are at the band edges, mainly near 2.7 um where the input drops sharply.

## Validation plan

- [x] Zero padding comparison: none, 512 and 8192 points (slide 37)
- [x] Apodization windows: boxcar, Happ-Genzel, Gaussian
- [x] Case 1, band pass filter: interferogram, zero padding and windows (slides 43 to 46)
- [x] Case 2, TS5: interferogram, retrieval, transmittance and windows (slides 48 to 53)

### V1: zero padding (slide 37)

Script: `compare_zero_padding.py`. Figure: `outputs/validation_zero_padding.png`.

| FFT length | Points in band | Spacing |
|---|---|---|
| 365 (none) | 98 | 54.8 cm^-1 |
| 512 | 138 | 39.1 cm^-1 |
| 8192 | 2206 | 2.44 cm^-1 |

Zero padding draws the same spectrum with more points. It does not improve resolution, which
depends on the maximum retardation.

### V2: apodization windows

Script: `compare_windows.py`. Figure: `outputs/validation_windows.png`.

| Window | Line width (FWHM) | Error, whole band | Error, without edges |
|---|---|---|---|
| Boxcar | 66.2 cm^-1 | 0.83 % | 0.31 % |
| Happ-Genzel | 99.8 cm^-1 | 1.03 % | 0.45 % |
| Gaussian | 110.5 cm^-1 | 1.20 % | 0.68 % |

Smoother windows remove the ripples but make sharp features wider. The boxcar width agrees
with the 66.6 cm^-1 target of slide 30.

The Gaussian width (`sigma = 0.38 * max retardation`) is our estimate from slide 46; the slides
do not give it.

### V3: case 1, band pass filter interferogram (slides 43 and 44)

Script: `case1_interferogram.py`. Outputs: `data/processed/case1_interferogram.csv` and
`outputs/validation_case1_interferogram.png`.

The filter is very narrow, so this case uses 50001 wavenumbers and a 0.05 um retardation step
(3641 points).

| Quantity | This code | Exact formula | Slide 44 |
|---|---|---|---|
| Amplitude at zero | 23.42 nA | 23.35 nA | about 23 nA |
| Amplitude near 91 um | 22.09 nA | 22.01 nA | about 22 nA |

### V4: case 1, retrieval (slides 45 and 46)

Script: `case1_retrieval.py`. Figure: `outputs/validation_case1_retrieval.png`.

| Case | Peak (um) | Height of &#124;B&#124; | Width (FWHM) |
|---|---|---|---|
| No zero padding | 1.5560 | 7.97e-9 | 30.4 nm (too coarse to measure well) |
| N = 8192 | 1.5515 | 1.11e-8 | 16.2 nm |
| N = 32768, boxcar | 1.5500 | 1.13e-8 | 16.0 nm |
| N = 32768, Happ-Genzel | 1.5500 | 6.19e-9 | 24.2 nm |
| N = 32768, Gaussian | 1.5500 | 5.42e-9 | 26.7 nm |

The boxcar width of 16.0 nm matches the 16 nm resolution at 1550 nm quoted on slide 27.
`|B|` is `|FFT| / number of samples`, the scale used on slides 45 and 46.

### V5: case 2, TS5 interferogram (slides 48 to 50)

Script: `case2_interferogram.py`. Outputs: `data/processed/case2_interferogram.csv` and
`outputs/validation_case2_interferogram.png`.

The light after the sample is `input power * exp(-absorbance)`.

| Quantity (DC removed) | This code | Slide 50 (read from plot) |
|---|---|---|
| Peak | 44.7 uA | about 42 uA |
| Minimum | -34.1 uA | about -34 uA |

Above about 2.59 um the TS5 absorbance is not measured; the last value is repeated.

### V6: case 2, TS5 retrieval (slides 51 and 52)

Script: `case2_retrieval.py`. Outputs: `data/processed/case2_retrieved.csv` and
`outputs/validation_case2_retrieval.png`.

`transmittance = spectrum with TS5 / spectrum without a sample`

| Peak (um) | True (digitized) | Retrieved | Slide 52 (read from plot) |
|---|---|---|---|
| 1.447 | 0.64 | 0.69 | about 0.72 |
| 1.693 | 0.53 | 0.59 | about 0.62 |
| 2.110 | 0.54 | 0.69 | about 0.72 |
| 2.247 | 0.33 | 0.55 | about 0.60 |
| 2.375 | 0.35 | 0.45 | about 0.50 |

RMS error of the retrieved transmittance from 1.15 to 2.55 um: 0.031.

The digitizing script removes the extra peak width caused by the thickness of the drawn line
(2.5 pixels on each side).

### V7: case 2, windows (slide 53)

Script: `case2_windows.py`. Figure: `outputs/validation_case2_windows.png`. The same window is
applied to the sample and the background.

| Peak (um) | Boxcar | Happ-Genzel | Gaussian |
|---|---|---|---|
| 1.447 | 0.69 | 0.79 | 0.81 |
| 1.693 | 0.59 | 0.71 | 0.73 |
| 2.110 | 0.69 | 0.77 | 0.78 |
| 2.247 | 0.55 | 0.67 | 0.69 |
| 2.375 | 0.45 | 0.59 | 0.61 |

Values are the lowest transmittance near each peak. Smoother windows remove the ripples and make
the dips shallower.

## Limitations

- The curves are digitized from low-resolution slide images, so they are estimates.
- The digitized data stops slightly inside 1.1 to 2.7 um. The end values are repeated there.
- TS5 data ends near 2.59 um. Values above that are not measured (`ts5_measured = 0`).
- Responsivity drops steeply near 2.7 um: the repeated end value is 0.47 A/W, while the slide curve reaches about 0.40 A/W.
- The very narrow filter in validation case 1 needs a much finer grid than 5001 points (see V3).
- The slide throughput uses `2 pi NA^2`. The small-angle formula `pi NA^2` would give half.

## Repository structure

```text
ftir-model/
├── .gitignore
├── README.md
├── requirements.txt
├── run_all.py
├── data/                 (generated, ignored by git)
│   ├── raw/
│   │   ├── responsivity.csv
│   │   ├── ts5_absorbance.csv
│   │   └── visibility.csv
│   └── processed/
│       ├── case1_interferogram.csv
│       ├── case2_interferogram.csv
│       ├── case2_retrieved.csv
│       ├── fft_input.csv
│       ├── grid.csv
│       ├── input_power.csv
│       ├── interferogram.csv
│       ├── interferogram_ac.csv
│       ├── responsivity.csv
│       ├── retardation.csv
│       ├── retrieved_spectrum.csv
│       ├── ts5_absorbance.csv
│       └── visibility.csv
├── outputs/              (generated, ignored by git)
│   ├── stage1_digitized.png
│   ├── stage1_grid.png
│   ├── stage2_input_power.png
│   ├── stage2_interferogram.png
│   ├── stage3_comparison.png
│   ├── stage3_retrieved.png
│   ├── validation_case1_interferogram.png
│   ├── validation_case1_retrieval.png
│   ├── validation_case2_interferogram.png
│   ├── validation_case2_retrieval.png
│   ├── validation_case2_windows.png
│   ├── validation_windows.png
│   └── validation_zero_padding.png
└── scripts/
    ├── build_retardation_grid.py
    ├── case1_interferogram.py
    ├── case1_retrieval.py
    ├── case2_interferogram.py
    ├── case2_retrieval.py
    ├── case2_windows.py
    ├── clean_curves.py
    ├── compare_spectra.py
    ├── compare_windows.py
    ├── compare_zero_padding.py
    ├── compute_input_power.py
    ├── compute_interferogram.py
    ├── digitize_curves.py
    ├── interpolate_curves.py
    ├── prepare_fft_input.py
    ├── remove_dc.py
    └── retrieve_spectrum.py
```
