# ERCOT System Planning

This repo models ERCOT's 2050 power system with [PyPSA-USA](https://pypsa-usa.readthedocs.io). It finds the least-cost system, then uses modelling to generate alternatives (MGA) to map every system that costs at most 5% more.

## Research Questions

1. What does the least-cost 2050 system build?
2. Within 5% of least cost, how much of each technology, and how much new transmission, can be built at least and at most?
3. How much transmission, battery storage and enhanced geothermal (EGS) is near-optimal, and what substitutes for each?
4. Which transmission corridors are worth expanding in every near-optimal system?
5. What is the trade-off between transmission, storage and clean firm power (EGS) when all three vary at once?

The published answers are in [`results/full/runs/2026-11-24_8zone_tx-1.0_slack-5/report.md`](results/full/runs/2026-11-24_8zone_tx-1.0_slack-5/report.md): 8 zones, 3-hour time steps, 5% slack. Earlier runs are in the git history.

## General Workflow

1. **Build the network.** PyPSA-USA builds ERCOT for 2050: plants, transmission, demand, weather and costs, merged into the 8 ReEDS zones.
2. **Apply our corrections** (`corrections.py`, listed below).
3. **Solve for least cost.**
4. **Run MGA.** Minimize and maximize each technology, each corridor, and combinations of EGS, battery and transmission, with total cost held within the slack of least cost.
5. **Report.** Figures and tables for each question go to one folder per run.

`analysis.py` runs all of it. `analysis.ipynb` runs the same steps interactively, with `analysis.py`'s settings.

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

## Our Changes to PyPSA-USA

All of them are in `corrections.py`.

**Data fixes** (always on):
- **Panhandle corridors.** ReEDS files the Panhandle (p48) under SPP, so PyPSA-USA leaves it as an island. We connect it to West and North, sized from PyPSA-USA's physical lines.
- **Fuel running costs.** PyPSA-USA's gas and coal running costs don't match its own fuel prices (e.g. free gas in the Panhandle). We set every unit to fuel price × heat rate + variable O&M.
- **Sunk transmission.** The construction cost of existing lines is sunk: left out of total cost and the MGA budget. Existing lines pay O&M only.
- **Existing batteries.** PyPSA-USA gives them an infinite lifetime. We give them the ATB lifetime.
- **EGS availability.** New EGS gets a fresh plant's availability, not PyPSA-USA's 2050 profile (that of an already-cooled reservoir).

**Scenario assumptions** (`SCENARIO` in `analysis.py`):

| Setting | Value | Source |
|---|---|---|
| New-transmission cost | ReEDS corridor cost × 1.0 | ReEDS |
| Transmission O&M | 1.5% of capital cost per year | [ReEDS](https://reeds-model.github.io/ReEDS/model_documentation.html) |
| Existing-plant lifetimes | wind, solar, CCGT, OCGT, coal 30 yr; batteries 15; biomass 45; gas steam and oil 50; nuclear 60; hydro 100. Merged fossil units are split by each plant's age | [NREL ATB 2024](https://atb.nlr.gov/electricity/2024/definitions); ReEDS (steam, oil) |
| Planning reserve margin | 10%, every time step, with PyPSA-USA's reserve constraint | [Brattle/Astrapé 2018](https://www.ercot.com/files/docs/2019/01/23/2018_12_20_ERCOT_MERM_Report_Final.pdf) |
| Investment tax credit | 30% for new batteries and EGS, on investment only | §48E base rate, kept indefinitely (a counterfactual: current law ends it after 2035) |

## Repo Layout

- `analysis.py`: the whole analysis: settings, the five research questions, Slurm-array stages for full mode
- `analysis.ipynb`: the same, interactive
- `corrections.py`: our changes to PyPSA-USA's network
- `pypsa_usa.py`: builds and loads PyPSA-USA's network, and applies its constraints
- `model.py`: least-cost and MGA solves, result summaries, the solve cache
- `plots.py`: the Texas map and chart helpers
- `config/`: PyPSA-USA settings not in `analysis.py` (`config.ercot.yaml`), and the settings file `analysis.py` writes for each build
- `data/`: map outlines of Texas and the zones
- `scripts/`: Slurm scripts for Stanford's Sherlock cluster
- `results/`: one folder per run (committed), plus a solve cache (not committed)
- `pypsa-usa/`: the PyPSA-USA clone, with its data and environment (not committed)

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
