#!/bin/bash
# Light-mode analysis in one job (HiGHS, ~10 min): sbatch scripts/light_run.sbatch <run-name>
#SBATCH --job-name=ercot-light
#SBATCH --partition=ramr
#SBATCH --time=1:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --output=logs/%x-%j.out
cd "$SLURM_SUBMIT_DIR"    # submit from the repo root: sbatch scripts/light_run.sbatch
source scripts/ipopt_env.sh       # in case PyPSA-USA rebuilds the light network
pypsa-usa/.venv/bin/python analysis.py --mode light --run-name "$1"
