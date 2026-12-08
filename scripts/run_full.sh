#!/bin/bash
# Submit the Sherlock analysis (hourly by default) as three chained Slurm stages (run from the login node; only submits):
#   1. single:     every single-target MGA solve, split over an array (each task also solves least cost once)
#   2. directions: the section-5 direction solves, split over an array (needs stage 1's axis maxima)
#   3. render:     analysis.py with everything cached: figures, tables and report.md in results/$MODE/
# Every solve is cached, so rerunning this after a failure only redoes what's missing.
#
#   RUN_NAME=my-run [MODE=full] [AFTER=<jobid>] [SLACK=0.05] [NETWORK=8zone] bash scripts/run_full.sh [N_SINGLE] [N_DIRECTIONS] [TIME_PER_TASK]
# MODE: hourly (default, 8,760 steps) or full (3-hour steps).
# SLACK: main MGA slack for this run (default: analysis.py's MAIN_SLACK).
# NETWORK: one of analysis.py's NETWORKS (default: analysis.py's NETWORK).
# AFTER: start only once that job (e.g. a network rebuild) has finished successfully.
# Figures and tables go to results/$MODE/runs/$RUN_NAME/ (default: date and time); earlier runs are kept.
set -euo pipefail
cd "$(dirname "$0")/.."
export MODE=${MODE:-hourly}   # read by full_stage.sbatch (sbatch passes the environment on)
N1=${1:-13}            # 76 single runs -> about 6 per task (Gurobi: ~43 min per solve hourly, ~4 min full)
N2=${2:-12}            # 60 directions  -> 5 per task
T=${3:-$([ "$MODE" = hourly ] && echo 8:00:00 || echo 4:00:00)}   # per task: 6-7 hourly solves need ~5 h
RUN_NAME=${RUN_NAME:-$(date +%Y-%m-%d_%H%M)}
MAXPAR=12              # concurrent tasks: each holds a token from Stanford's shared Gurobi license server
# serc only: arrays requesting "ramr,serc" sat in BadConstraints
COMMON=(--partition=serc --cpus-per-task=8 --mem=48G --output=logs/%x-%A_%a.out)
STAGE=scripts/full_stage.sbatch

AFTER_DEP=${AFTER:+--dependency=afterok:$AFTER}
SLACK_ARG="${SLACK:+--main-slack $SLACK} ${NETWORK:+--network $NETWORK}"
j1=$(sbatch --parsable "${COMMON[@]}" $AFTER_DEP --job-name=ercot-single --time=$T --array=0-$((N1 - 1))%$MAXPAR \
     $STAGE --stage single --task-from-array --ntasks $N1 $SLACK_ARG)
j2=$(sbatch --parsable "${COMMON[@]}" --job-name=ercot-dirs --time=$T --array=0-$((N2 - 1))%$MAXPAR \
     --dependency=afterok:$j1 \
     $STAGE --stage directions --task-from-array --ntasks $N2 $SLACK_ARG)
j3=$(sbatch --parsable --partition=serc --cpus-per-task=2 --mem=32G --output=logs/%x-%j.out \
     --job-name=ercot-render --time=2:00:00 --dependency=afterok:$j2 \
     $STAGE --run-name "$RUN_NAME" $SLACK_ARG)
echo "single: $j1  directions: $j2  render: $j3  ->  results/$MODE/runs/$RUN_NAME/"
