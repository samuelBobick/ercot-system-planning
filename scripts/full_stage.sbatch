#!/bin/bash
# One task of a full-mode stage (submitted by scripts/run_full.sh): passes its arguments to analysis.py.
cd /home/groups/ramr/sbobick/ercot-system-planning
ml math gurobi/11.0.2          # Gurobi license: Stanford token server
exec pypsa-usa/.venv/bin/python analysis.py --mode "${MODE:-full}" "$@"   # MODE=hourly for hourly runs
