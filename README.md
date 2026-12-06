# ERCOT System Planning

A capacity-expansion study of ERCOT's 2050 power system, built on [PyPSA-USA](https://pypsa-usa.readthedocs.io). It solves for the least-cost system, then uses modelling to generate alternatives (MGA) to map the systems that cost at most a few percent more. Its questions:

1. What does the least-cost 2050 system build?
2. Within 5% of least cost, how much of each technology, and how much new transmission, can the system build at least and at most?
3. How much transmission, battery storage and enhanced geothermal (EGS) is near-optimal, and what substitutes for each?
4. Which transmission corridors are worth expanding in every near-optimal system?
5. What is the trade-off between transmission, storage and clean firm power (EGS) when all three vary at once?

## Results

The published run is [`results/full/runs/2026-11-24_8zone_tx-1.0_slack-5/`](results/full/runs/2026-11-24_8zone_tx-1.0_slack-5/report.md): 8 zones, 3-hour time steps, 5% MGA slack. Its [`report.md`](results/full/runs/2026-11-24_8zone_tx-1.0_slack-5/report.md) has every figure and table, and [`run_settings.yaml`](results/full/runs/2026-11-24_8zone_tx-1.0_slack-5/run_settings.yaml) records every setting. Earlier runs (other scenarios, light mode, hourly resolution, the 24-node network) are in the git history. `results/diagnostics/` holds side analyses: least cost at different time resolutions, and least-cost diagnostics.

To reproduce it, follow [Setup](#setup), then run [full mode](#full-mode-on-sherlock) with `NETWORK=8zone`.

## Data

Almost everything comes from **[PyPSA-USA](https://pypsa-usa.readthedocs.io)**. The exceptions are listed under [Our changes to PyPSA-USA](#our-changes-to-pypsa-usa).

- **Grid:** ERCOT's power plants and transmission lines, grouped into the 8 ReEDS zones with ReEDS transfer limits (`--network 8zone`, used for the published run). `analysis.py` also offers a 24-node network built from PyPSA-USA's TAMU synthetic grid (`--network 24node`, the script's default).
- **Demand:** NREL's Electrification Futures Study (2050, reference case).
- **Wind and solar:** GODEEEP weather data for 2050.
- **New-build options:** onshore wind, solar PV, CCGT, OCGT, nuclear, SMR, EGS and batteries (2–10 hours). Floating offshore wind, gas with CCS, hydrogen turbines and new coal are not offered. Set in `extendable_carriers` in `analysis.py`.
- **Costs:** NREL's Annual Technology Baseline (2050). The ATB scenario is a setting in `analysis.py`, currently **Advanced** (aggressive technology improvement).

## Our changes to PyPSA-USA

`corrections.py` holds the only changes this repo makes to PyPSA-USA's network. They come in two kinds:
- **Data fixes:** always on, wherever PyPSA-USA's network is wrong or inconsistent with its own data. Their few settings are constants in `corrections.py`.
- **Scenario assumptions:** set per run in the `SCENARIO` block of `analysis.py`, next to the other run settings. `corrections.py` only holds the code that applies them.

Every run's `run_settings.yaml` records both: `scenario:` and `data_fixes:`. The scenario is also part of the solve-cache key. Without a scenario (`SCENARIO = None`) you get PyPSA-USA's own costs, with the data fixes still applied.

### Data fixes (always on)

- **Panhandle corridors.** ERCOT's Panhandle substations sit in ReEDS zone p48, which ReEDS treats as SPP. ReEDS therefore has no p48 to ERCOT transfer limit, and PyPSA-USA leaves the zone as an island with about 4 GW of wind. We add links from p48 to p60 (1.5 GW) and p63 (3.4 GW). Their capacity is PyPSA-USA's own physical line ratings times its `s_max_pu` (0.7). Their length and build cost come from the ReEDS cost file PyPSA-USA already uses.
- **Gas and coal running costs (all zones).** PyPSA-USA's gas running costs don't follow from its own fuel prices. Every gas plant has an EIA gas price stored (about $3.1–3.3/MMBtu in every zone), and gas price × 3.412 ÷ efficiency + variable O&M reproduces its CCGT cost in North, Central, South and Houston. But three things don't match:
  - **Panhandle (p48):** $0/MWh, because it's the one zone tagged as SPP. Once the corridors above connect it, the model builds about 37 GW of "free" OCGT there.
  - **West (p60) and Far West (p62):** CCGT at $5.4 and $13.5/MWh, equivalent to gas at about $0.5 and $1.9/MMBtu. That made the model build all its new CCGT in West.
  - **OCGT:** $19–46/MWh, versus $46–50 from the same formula, in every zone.

  We set every CCGT and OCGT, existing and new, to that formula using PyPSA-USA's own fields. New plants use their zone's existing gas price and variable O&M. Result: CCGT about $25–26/MWh and OCGT about $46–50/MWh everywhere. Coal had the same mismatch, $4–8/MWh too low (North $23.4 against $29.1 from its own fuel price), and gets the same formula: $25–35/MWh.
- **Sunk cost of existing transmission.** PyPSA-USA charges every corridor its yearly construction payment on its *whole* capacity, so today's grid pays to be rebuilt every year (about $1.9 bn/yr at ReEDS costs). Existing plants pay only fixed O&M. We treat lines the same way: the construction cost of existing capacity is sunk, and left out of the total system cost and so out of the MGA budget. Existing lines then pay only the scenario's transmission O&M (below). New capacity pays its annualized capital cost (60 years at 4.4%, PyPSA-USA's values) plus O&M.
- **Battery lifetime.** New batteries already have a 20-year lifetime (ATB). But PyPSA-USA gives today's batteries no build year and an infinite lifetime, so they never retire. We give existing batteries a build year and the 20-year life. The scenario's `lifetimes` can override that lifetime; it's currently 15 years, from ATB.
  - **Build year:** PyPSA-USA merges plants by zone, so we use the latest in-service year of any Texas battery in its plant data. That's 2028; they were built 2010–2026, with proposed ones through 2028.
  - **Effect:** all of today's ~25.6 GW retires before 2050: by 2048 with 20 years, by 2043 with 15.
  - **Setting:** `BATTERY_LIFETIME` (default), or `lifetimes["battery"]` in the scenario.
- **EGS availability.** PyPSA-USA's EGS data gives hourly availability for 2030, 2040 and 2050, averaging 0.84, 0.79 and 0.27, with a deep summer dip by 2050. A plant built in 2050 got the 2050 profile: about a third of a new plant's output, most likely a plant whose reservoir has already cooled.
  - **Fix:** new EGS gets the 2030 profile, a fresh plant (average 0.84), moved to the 2050 calendar.
  - **Accuracy:** in full mode the method reproduces PyPSA-USA's own 2050 profile exactly. Light mode averages within each of its 30 time steps, a close approximation.
  - **Setting:** `EGS_PROFILE_YEAR`.

### Scenario assumptions (`SCENARIO` in `analysis.py`)

- **Transmission capital cost** (`tx_capex_multiplier`, currently 1.0, ReEDS as is). New lines cost each corridor's ReEDS 500 kV cost (overnight, routed, 2023 USD, excluding substations) times this multiplier.
  - **At 1.0 (ReEDS as is):** $1,444–2,423/MW-km, median $2,212.
  - **At 1.5:** $2,170–3,630/MW-km, median about $3,320.
- **Transmission fixed O&M** (`tx_fom`, currently 1.5%/yr). It applies to all lines, existing and new. That's the value [ReEDS](https://reeds-model.github.io/ReEDS/model_documentation.html) uses for all transmission, and the Danish Energy Agency value in [PyPSA technology-data](https://github.com/PyPSA/technology-data/blob/master/inputs/manual_input.csv). PyPSA-USA itself has none.
- **Existing plant lifetimes** (`lifetimes`). A plant is retired in 2050 if build year + lifetime ≤ 2050. These apply to **existing** plants only; new builds keep PyPSA-USA's lifetimes, which set how their construction cost is spread over the years.

  | Technology | Lifetime (years) | Source |
  |---|---|---|
  | Onshore wind, utility solar PV | 30 | [NREL ATB 2024, technical life](https://atb.nlr.gov/electricity/2024/definitions) |
  | Battery (Li-ion) | 15 | NREL ATB 2024 |
  | CCGT, OCGT (combustion turbines and engines), coal | 30 | NREL ATB 2024 ("design technical life") |
  | Gas steam turbines (labelled "OCGT" in PyPSA-USA), oil | 50 | ReEDS model documentation |
  | Nuclear | 60 | NREL ATB 2024 |
  | Biomass | 45 | NREL ATB 2024 |
  | Hydropower | 100 | NREL ATB 2024 |

  - **Per-plant ages:** PyPSA-USA merges each zone's plants into one unit with their average build year, so old and new plants retire together. For CCGT, OCGT and steam, coal and oil, we split each merged unit using PyPSA-USA's plant data (EIA, existing and proposed plants, placed in zones by location). One part is plants past their own lifetime by 2050 (or with an EIA planned retirement date before then), the other is plants still in service. Steam turbines get the steam lifetime.
  - **Other technologies:** wind, solar, nuclear, biomass, hydro and batteries keep PyPSA-USA's build years with the lifetime above.
  - **Effect** (in service in 2050): CCGT 4.7 GW of 47.0, OCGT and steam 6.5 of 25.9, coal 0 of 13.8, nuclear 2.4 of 5.1, wind 2.5 of 42.7, solar 49.4 of 49.8, batteries 0 of 25.6.
  - **Caveat:** ATB's 30 years for gas and coal is a design life. Real US plants often run 40–60 years, so this case retires the fossil fleet early.
  - **Setting:** `lifetimes = None` keeps PyPSA-USA's merged units and lifetimes (gas 55, coal 70).
- **Planning reserve margin** (`prm`, currently 10%). This uses PyPSA-USA's own energy-backed reserve constraint (`ERM`), across all of Texas. In every time step, each zone has to cover 110% of its demand from:
  - generators at their availability;
  - batteries backed by their own reserve stored energy;
  - imports over the lines.

  10% matches ERCOT's market-equilibrium reserve margin, 10.25% in the [Brattle/Astrapé 2018 study](https://www.ercot.com/files/docs/2019/01/23/2018_12_20_ERCOT_MERM_Report_Final.pdf); ERCOT's actual planning margins were 8.6% for summer 2019 and 10.6% for summer 2020. Applying it in every time step is stricter than ERCOT's peak-hour accounting. `None` turns it off; without it, the least-cost solution's tightest hour has about a 0.3% margin.
- **Storage and geothermal tax credit.** The One Big Beautiful Bill Act (2025) kept the IRA's §45Y/§48E credits for storage and geothermal, but phases them out for projects that begin construction after 2033 (75% in 2034, 50% in 2035, none from 2036) ([Pierce Atwood](https://www.pierceatwood.com/alerts/congress-phases-out-energy-tax-credits), [Kirkland](https://www.kirkland.com/publications/kirkland-alert/2025/08/one-big-beautiful-bill-act-brings-big-changes-to-green-energy-tax-credits)). Our 2050 build year would get nothing under the law as written. So a credit here is a **counterfactual policy case**. The current choice is the 30% base §48E ITC, kept indefinitely for new batteries (all durations) and new EGS.
  - **Investment only:** PyPSA-USA's `itc_modifier` would cut a plant's whole yearly cost, fixed O&M included, so we keep it at 0. Instead `corrections.py` cuts only the investment part, after PyPSA-USA's 10% monetization cost.
  - **Effect:** new-battery costs fall about 21% and EGS about 24.5% (not the full 27%).
  - **Settings:** `itc_rate` and `itc_technologies` (batteries and EGS only).

## Setup

PyPSA-USA lives inside this repo, in `pypsa-usa/` (git-ignored). This repo has no environment of its own. It uses PyPSA-USA's, which is managed with [uv](https://docs.astral.sh/uv/).

From the repo folder:

```bash
git clone https://github.com/PyPSA/pypsa-usa.git pypsa-usa
cd pypsa-usa
git checkout 3d67e20                       # the PyPSA-USA version every published run used
uv venv --python 3.11 --prompt pypsa-usa
uv sync                                    # PyPSA-USA's packages
uv pip install ipykernel nbconvert         # lets Jupyter / VS Code run the notebook
uv run python -m ipykernel install --user --name pypsa-usa --display-name "pypsa-usa (3.11)"
```

Run `uv pip install ipykernel nbconvert` again after any later `uv sync`, because `uv sync` removes packages PyPSA-USA doesn't list.

The first network build downloads PyPSA-USA's input data (several GB). PyPSA-USA's `cluster_resources` step needs the `ipopt` executable on `PATH`; `scripts/ipopt_env.sh` installs it with micromamba (expected at `pypsa-usa/.micromamba/bin/micromamba`). Full mode needs a [Gurobi](https://www.gurobi.com) license.

## Using This Repo

`analysis.py` produces the published results. `analysis.ipynb` is an interactive light-mode version of the same analysis, for exploring on a laptop. It has its own settings cells, which are older than `analysis.py`'s: ATB Moderate, a wider technology list, a 1% main slack, and no `SCENARIO` block.

```bash
pypsa-usa/.venv/bin/python analysis.py --mode light --network 8zone   # a few minutes on a laptop, HiGHS
```

`python analysis.py --help` lists every option (mode, network, main slack, run name, Slurm-array stages).

To use the notebook:

1. **Open `analysis.ipynb`** with the `pypsa-usa (3.11)` kernel.
2. **Edit the PyPSA-USA settings cell** if you want different settings (region, zones, demand, costs, tax credits, ...). The notebook builds PyPSA-USA's network for you. It takes seconds if nothing changed, and a rebuild if something did.
3. **Pick a run mode** in the run-settings cell:
   - `"light"` runs the whole notebook in about 3 minutes on a laptop. Use it for quick previews.
   - `"full"` uses PyPSA-USA's full resolution. It's slow, so run it on an HPC cluster such as Sherlock.
4. **Run all cells.** Results are saved in `results/<mode>/`, so later runs only redraw the charts.

To build a network without the notebook (e.g. as a batch job on Sherlock):

```bash
cd pypsa-usa/workflow
../.venv/bin/snakemake --cores 4 resources/ercot/networks/texas/elec_s75_c8_ec_lvopt_REM-3h.nc \
    --configfile ../../config/config.ercot.yaml ../../config/notebook_settings.yaml
```

### Full mode on Sherlock

Full mode solves with Gurobi, because HiGHS takes over 2.5 hours per full-mode solve. Gurobi takes about 4 minutes. A full run is about 140 solves, so `scripts/run_full.sh` splits them over Slurm job arrays. Submit everything from the repo root:

```bash
sbatch scripts/setup_and_build.sbatch                    # uv env (needs gcc/12), ipopt (scripts/ipopt_env.sh), full-mode network
RUN_NAME=my-run NETWORK=8zone bash scripts/run_full.sh   # Slurm arrays: single-target MGA -> directions -> figures (about 2 h)
```

The job scripts are written for Stanford's Sherlock cluster. On another cluster, change the `--partition` names (`serc`, `ramr`), the module lines (`ml gcc/12.4.0`, `ml math gurobi/11.0.2`, which gets Gurobi from Sherlock's site license), and `MAXPAR` in `run_full.sh` (concurrent Gurobi tokens).

### Where results go

Each run gets its own folder, so different runs never overwrite each other:

```
results/<mode>/
  runs/index.md                   one line per run: date, repo version, cost, CO2, transmission
  runs/<run-name>/report.md       every table, with the figures inline
  runs/<run-name>/run_settings.yaml   every setting, the network, corrections and code versions used
  runs/<run-name>/figures/, tables/
  cache/                          one .pkl per solve, shared by all runs (not committed)
```

The run name is `--run-name` (`RUN_NAME=` for `run_full.sh`); it defaults to the date and time. `analysis.py` refuses to reuse a run folder unless you pass `--overwrite`. A solve's cache key covers the network file, `corrections.VERSION`, the `SCENARIO` values, the summary format (`model.SUMMARY_VERSION`), the solver and its options, and the MGA target and slack. So a new run reuses only solves that would come out identical, and redraws in about a minute if nothing changed.

On Sherlock, PyPSA-USA's `data/`, `resources/`, `results/`, `cutouts/` and `logs/` folders in `pypsa-usa/workflow/` were symlinks into `$SCRATCH`, to stay within the home quota. That's optional: everything there can be downloaded or rebuilt again.

## What's in Here

| File | What it is |
|---|---|
| `analysis.ipynb` | The main analysis: maps, technology ranges, transmission, emissions |
| `analysis.py` | The full analysis as a script (produces the published results), with Slurm-array stages for full mode (`scripts/run_full.sh`) |
| `pypsa_usa.py` | Loads PyPSA-USA's network and applies its constraints |
| `corrections.py` | Our changes to PyPSA-USA's network: data fixes, and the code for the scenario assumptions set in `analysis.py` |
| `model.py` | Least-cost and MGA solves, result summaries, saved-run cache |
| `plots.py` | Colors, the Texas map, and chart helpers |
| `config/config.ercot.yaml` | The PyPSA-USA settings not in the notebook: run name, `simpl`, solver |
| `config/notebook_settings.yaml` | Written by `analysis.py` or the notebook from their PyPSA-USA settings (don't edit by hand) |
| `pypsa-usa/` | The PyPSA-USA clone, with its data and its uv environment (not committed) |
| `data/` | Map outlines of Texas and the 8 zones |
| `scripts/run_full.sh`, `scripts/*.sbatch` | Slurm job scripts: setup and network build, full-mode stages, light run, network rebuilds, diagnostics |
| `scripts/compare_resolution.py`, `scripts/diagnose_least_cost.py` | The side analyses in `results/diagnostics/` |
| `scripts/export_pypsa_usa.py` | Regenerates the map outlines from PyPSA-USA |
| `results/` | Runs (`results/<mode>/runs/`, committed), diagnostics, and the solve cache (`results/<mode>/cache/`, safe to delete) |

## License

[MIT](LICENSE). PyPSA-USA, which this repo builds on and doesn't redistribute, is also MIT-licensed.
