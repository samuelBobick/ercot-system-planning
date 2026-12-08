#!/bin/bash
# Rebuild PyPSA-USA's hourly, full- and light-mode networks after a PyPSA-USA setting change (e.g. the ATB scenario).
#SBATCH --job-name=ercot-rebuild
#SBATCH --partition=serc
#SBATCH --time=6:00:00
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --output=logs/%x-%j.out
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"    # submit from the repo root: sbatch scripts/rebuild_networks.sbatch
source scripts/ipopt_env.sh
PY=pypsa-usa/.venv/bin/python
date; $PY analysis.py --mode hourly --build-only --cores $SLURM_CPUS_PER_TASK
date; $PY analysis.py --mode full --build-only --cores $SLURM_CPUS_PER_TASK
date; $PY analysis.py --mode light --build-only --cores $SLURM_CPUS_PER_TASK
date
