#!/bin/bash
# Set up PyPSA-USA's uv environment, build the hourly network (MODE=full: 3-hour), and time one least-cost + one MGA solve.
#SBATCH --job-name=ercot-build
#SBATCH --partition=ramr,serc
#SBATCH --time=10:00:00
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --output=logs/%x-%j.out
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"    # submit from the repo root: sbatch scripts/setup_and_build.sbatch
export UV_LINK_MODE=copy UV_CACHE_DIR=$SCRATCH/.cache/uv XDG_CACHE_HOME=$SCRATCH/.cache PIP_CACHE_DIR=$SCRATCH/.cache/pip
ml purge; ml gcc/12.4.0; export CC=gcc CXX=g++   # some PyPSA-USA deps build from source and need C99+

cd pypsa-usa
[ -d .venv ] || uv venv --python 3.11 --prompt pypsa-usa
uv sync
cd ..
source scripts/ipopt_env.sh
PY=pypsa-usa/.venv/bin/python
$PY -c "import pypsa, linopy, highspy, sys; print(sys.version); print('pypsa', pypsa.__version__, 'linopy', linopy.__version__, 'highspy', highspy.__version__ if hasattr(highspy,'__version__') else '?')"
(cd pypsa-usa && git log -1 --format='pypsa-usa %h %ad')

date; time $PY analysis.py --mode ${MODE:-hourly} --build-only --cores $SLURM_CPUS_PER_TASK
date; time $PY analysis.py --mode ${MODE:-hourly} --stage single --task 0 --ntasks 1000
date
