# FTIR Spectrometer Model

A Python version of an ideal FTIR spectrometer model, following the NeoSpectra slide deck
"FTIR Spectrometer Model" (Mohamed Badr, January 2020). We use the values given in the slides.

## Progress

- [x] **Stage 1: Data preparation**
  - [x] Digitize the visibility, responsivity and TS5 curves
  - [x] Sort, remove duplicates, convert visibility to a fraction
  - [x] Interpolate onto an evenly spaced wavenumber grid
- [ ] Stage 2: Forward model (spectrum to interferogram)
- [ ] Stage 3: Retrieval (interferogram to spectrum)
- [ ] Validation cases

## Setup

```bash
pip install -r requirements.txt
```

Put `FTIR_Spectrometer_Model.pdf` in the repo root. PDFs are ignored by git.

`data/` and `outputs/` are not committed. The scripts below generate them from the PDF.

## Run

Run from the repo root, in this order:

```bash
python scripts/digitize_curves.py FTIR_Spectrometer_Model.pdf
python scripts/clean_curves.py
python scripts/interpolate_curves.py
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

## Limitations

- The curves are digitized from low-resolution slide images, so they are estimates.
- The digitized data stops slightly inside 1.1 to 2.7 um. The end values are repeated there.
- TS5 data ends near 2.59 um. Values above that are not measured (`ts5_measured = 0`).
- Responsivity drops steeply near 2.7 um: the repeated end value is 0.47 A/W, while the slide curve reaches about 0.40 A/W.
- The very narrow filter in validation case 1 will need a much finer grid than 5001 points.

## Repository structure

```text
ftir-model/
├── .gitignore
├── README.md
├── requirements.txt
├── data/                 (generated, ignored by git)
│   ├── raw/
│   │   ├── responsivity.csv
│   │   ├── ts5_absorbance.csv
│   │   └── visibility.csv
│   └── processed/
│       ├── grid.csv
│       ├── responsivity.csv
│       ├── ts5_absorbance.csv
│       └── visibility.csv
├── outputs/              (generated, ignored by git)
│   ├── stage1_digitized.png
│   └── stage1_grid.png
└── scripts/
    ├── clean_curves.py
    ├── digitize_curves.py
    └── interpolate_curves.py
```
