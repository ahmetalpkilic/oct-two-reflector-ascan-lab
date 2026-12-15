#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/python -m pip install -q -r requirements.txt
export MPLCONFIGDIR="$PWD/.venv/mplconfig"
.venv/bin/python -m unittest -v
.venv/bin/python lab.py "$@"
.venv/bin/python calibration.py
.venv/bin/python bandwidth.py
.venv/bin/python lateral.py
.venv/bin/python phase_sensitivity.py

.venv/bin/python noise_sensitivity.py
.venv/bin/python scale_uncertainty.py

.venv/bin/python spacer_validation.py

.venv/bin/python acceptance_margin.py
