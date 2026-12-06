#!/bin/bash
# Build the hourly network, then least cost at 3-hour and hourly resolution (scripts/compare_resolution.py).
#SBATCH --job-name=ercot-hourly
#SBATCH --partition=serc
#SBATCH --time=6:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=160G
#SBATCH --output=logs/%x-%j.out
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"    # submit from the repo root: sbatch scripts/compare_resolution.sbatch
source scripts/ipopt_env.sh
ml math gurobi/11.0.2
PY=pypsa-usa/.venv/bin/python
date; $PY analysis.py --mode hourly --build-only --cores $SLURM_CPUS_PER_TASK
date; $PY scripts/compare_resolution.py full hourly --name "${1:-$(date +%Y-%m-%d)_resolution}" 2>&1 | grep -v "INFO" 
date
