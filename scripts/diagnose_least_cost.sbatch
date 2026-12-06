#!/bin/bash
# Least-cost diagnostics, light and full mode (see scripts/diagnose_least_cost.py).
#SBATCH --job-name=ercot-diag
#SBATCH --partition=serc
#SBATCH --time=2:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --output=logs/%x-%j.out
cd "$SLURM_SUBMIT_DIR"    # submit from the repo root: sbatch scripts/diagnose_least_cost.sbatch
source scripts/ipopt_env.sh       # the light-mode network build may run PyPSA-USA's cluster step
ml math gurobi/11.0.2
pypsa-usa/.venv/bin/python scripts/diagnose_least_cost.py "$@"
