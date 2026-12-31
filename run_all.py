"""Run the whole pipeline and generate every data file and figure.

Usage: python run_all.py [path/to/FTIR_Spectrometer_Model.pdf]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_PDF = ROOT / "FTIR_Spectrometer_Model.pdf"

# the order matters: each script uses the files made by the ones before it
SCRIPTS = [
    "digitize_curves.py",
    "clean_curves.py",
    "interpolate_curves.py",
    "compute_input_power.py",
    "build_retardation_grid.py",
    "compute_interferogram.py",
    "remove_dc.py",
    "prepare_fft_input.py",
    "retrieve_spectrum.py",
    "compare_spectra.py",
    "compare_zero_padding.py",
    "compare_windows.py",
    "case1_interferogram.py",
    "case1_retrieval.py",
    "case2_interferogram.py",
    "case2_retrieval.py",
    "case2_windows.py",
]


def main():
    pdf = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_PDF
    if not pdf.is_file():
        sys.exit(f"PDF not found: {pdf}\n{__doc__}")

    for number, script in enumerate(SCRIPTS, start=1):
        print(f"\n[{number}/{len(SCRIPTS)}] {script}", flush=True)
        command = [sys.executable, str(ROOT / "scripts" / script)]
        if script == "digitize_curves.py":
            command.append(str(pdf))
        # check=True stops the pipeline as soon as one script fails
        subprocess.run(command, cwd=ROOT, check=True)

    print(f"\nDone. Data is in {ROOT / 'data'}, figures are in {ROOT / 'outputs'}.")


if __name__ == "__main__":
    main()
