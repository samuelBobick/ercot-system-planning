# ERCOT System Planning

This repo models ERCOT's 2050 power system with [PyPSA-USA](https://pypsa-usa.readthedocs.io). It finds the least-cost system, then uses [modelling to generate alternatives (MGA)](https://docs.pypsa.org/latest/examples/mga/) to map every system that costs at most 5% more. The published results are in [`results/full/runs/2026-11-24_8zone_tx-1.0_slack-5/report.md`](results/full/runs/2026-11-24_8zone_tx-1.0_slack-5/report.md).

## Data

Everything comes through PyPSA-USA unless noted.

| Data | Source |
|---|---|
| Plants and transmission | EIA plant data, merged into the 8 [ReEDS](https://reeds-model.github.io/ReEDS/) zones, with ReEDS transfer limits between them |
| Demand | NREL [Electrification Futures Study](https://data.nlr.gov/submissions/126), 2050, reference case, moderate speed |
| Wind and solar | GODEEEP weather, RCP 8.5 (cooler), 2050 |
| Technology costs | NREL [Annual Technology Baseline](https://atb.nlr.gov), Advanced scenario, Market case, 2050 |
| Fuel prices | EIA plant data and Annual Energy Outlook (reference) |
| Transmission costs | ReEDS 500 kV corridor costs |
| EGS | PyPSA-USA's EGS supply curves and availability profiles |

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

The first run downloads PyPSA-USA's input data (several GB) and builds the network. That needs the `ipopt` executable on `PATH` (`scripts/ipopt_env.sh` installs it with micromamba). Full mode needs a [Gurobi](https://www.gurobi.com) license.

## Running

On a laptop (light mode: 30 time steps, HiGHS, a few minutes):

```bash
pypsa-usa/.venv/bin/python analysis.py --mode light
```

The published run (full mode: 3-hour steps, Gurobi, about 140 solves) on Sherlock, from the repo root:

```bash
sbatch scripts/setup_and_build.sbatch    # environment and network
RUN_NAME=my-run bash scripts/run_full.sh # Slurm arrays, about 2 hours
```

On another cluster, change the partitions and module lines in `scripts/`. `python analysis.py --help` lists every option (`--network 24node` uses a 24-node version of the grid).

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
