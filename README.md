# ENERGY 176/276 Final Project: ERCOT System Planning

This repo models ERCOT's 2050 power system with [PyPSA-USA](https://pypsa-usa.readthedocs.io). It finds the least-cost system, then uses [modelling to generate alternatives (MGA)](https://docs.pypsa.org/latest/examples/mga/) to map every system that costs at most 5% more.

## Setup

PyPSA-USA lives inside this repo, and this repo uses PyPSA-USA's [uv](https://docs.astral.sh/uv/) environment:

```bash
git clone https://github.com/PyPSA/pypsa-usa.git pypsa-usa
cd pypsa-usa
git checkout 3d67e20                 # the version the published run used
uv venv --python 3.11 --prompt pypsa-usa
uv sync
uv pip install ipykernel nbconvert   # for the notebook; repeat after any uv sync
uv run python -m ipykernel install --user --name pypsa-usa --display-name "pypsa-usa (3.11)"
```

The first run downloads PyPSA-USA's input data (several GB) and builds the network. That needs the `ipopt` executable on `PATH` (`scripts/ipopt_env.sh` installs it with micromamba). Hourly and full modes need a [Gurobi](https://www.gurobi.com) license.

## Running

On a laptop (light mode: 30 time steps, HiGHS, a few minutes):

```bash
pypsa-usa/.venv/bin/python analysis.py --mode light
```

The published run (hourly mode: all 8,760 hours, Gurobi, about 140 solves) on Sherlock, from the repo root:

```bash
sbatch scripts/setup_and_build.sbatch    # environment and network
RUN_NAME=my-run bash scripts/run_full.sh # Slurm arrays, roughly 10-12 hours
```

`MODE=full` in front of either command uses 3-hour steps instead (about 10x faster). On another cluster, change the partitions and module lines in `scripts/`. `python analysis.py --help` lists every option (`--network 24node` uses a 24-node version of the grid).

## Output Files

Each run writes to `results/<mode>/runs/<run-name>/`:

- **`report.md`**: every figure and table, by research question
- **`run_settings.yaml`**: every setting, and the code versions used
- **`figures/`, `tables/`**: the figures (PNG) and tables (CSV)

`results/<mode>/runs/index.md` lists every run. Solves are cached in `results/<mode>/cache/`, so a re-run only solves what changed.

## Commit Convention

This repo follows the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) message convention.

## License

[MIT](LICENSE)
