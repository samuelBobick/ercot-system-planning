#!/bin/bash
# Build every PyPSA-USA step that doesn't depend on a failing download (--keep-going).
#SBATCH --job-name=ercot-prebuild
#SBATCH --partition=ramr,serc
#SBATCH --time=6:00:00
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --output=logs/%x-%j.out
set -uo pipefail
source /home/groups/ramr/sbobick/ercot-system-planning/scripts/ipopt_env.sh
cd /home/groups/ramr/sbobick/ercot-system-planning/pypsa-usa/workflow
../.venv/bin/snakemake resources/ercot/networks/texas/elec_s75_c8_ec_lvopt_REM-3h.nc \
    --cores $SLURM_CPUS_PER_TASK --keep-going --scheduler greedy --rerun-triggers mtime \
    --configfile ../../config/config.ercot.yaml ../../config/notebook_settings.yaml 2>&1 | grep -av "Progress:"
