#!/bin/bash
# Timing test: least-cost + one MGA full-mode solve with Gurobi and PyPSA-USA's gurobi-default options
# (barrier, 8 threads, no crossover). Separate results dir, so the main cache is untouched.
#SBATCH --job-name=ercot-grbtest
#SBATCH --partition=ramr,serc
#SBATCH --time=6:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --output=logs/%x-%j.out
cd /home/groups/ramr/sbobick/ercot-system-planning; ml math gurobi/11.0.2   # Sherlock site license (token server)
pypsa-usa/.venv/bin/python - <<'PY'
import time, yaml, analysis as a
from pathlib import Path
from pypsa_usa import PyPSAUSA, build_network
from model import Study
opts = yaml.safe_load(open("pypsa-usa/workflow/repo_data/config/config.default.yaml"))["solving"]["solver_options"]["gurobi-default"]
print("options", opts, flush=True)
usa = PyPSAUSA(a.PYPSA_USA, build_network(a.PYPSA_USA, a.PYPSA_USA_SETTINGS, a.TRANSMISSION, a.TIME_OPTS["full"], build=False))
study = Study(usa, dict(solver_name="gurobi", **opts), Path("results/full-gurobi-test"))
t = time.time(); lc = study.run(); print(f"least cost: {time.time() - t:.0f} s, ${lc['cost']:.3f} bn/yr", flush=True)
t = time.time(); r = study.run("tx", "max", a.MAIN_SLACK); print(f"MGA tx max: {time.time() - t:.0f} s, {r['tx_twkm']:.2f} TW-km", flush=True)
PY
