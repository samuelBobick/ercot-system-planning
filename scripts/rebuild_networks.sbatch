#!/bin/bash
# Rebuild PyPSA-USA's full- and light-mode networks after a PyPSA-USA setting change (e.g. the ATB scenario).
#SBATCH --job-name=ercot-rebuild
#SBATCH --partition=serc
#SBATCH --time=6:00:00
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --output=logs/%x-%j.out
set -euo pipefail
cd /home/groups/ramr/sbobick/ercot-system-planning
source scripts/ipopt_env.sh
PY=pypsa-usa/.venv/bin/python
date; $PY analysis.py --mode full --build-only --cores $SLURM_CPUS_PER_TASK
date; $PY analysis.py --mode light --build-only --cores $SLURM_CPUS_PER_TASK
date
