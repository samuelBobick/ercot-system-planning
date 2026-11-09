# ERCOT System Planning with MGA

What could Texas's 2050 power grid look like if we're willing to pay a little more than the cheapest option?

This project finds the least-cost ERCOT grid for 2050, then uses **Modeling to Generate Alternatives (MGA)** to explore every other grid that costs at most a few percent more. It answers questions like:

- Which technologies are **must-builds**, and which are optional?
- How much **new transmission** is needed, and which lines?
- How much cleaner can the grid get for 5% more money?

## Data

Almost everything comes from **[PyPSA-USA](https://pypsa-usa.readthedocs.io)**. The one exception is listed under [Our corrections](#our-corrections).

- **Grid:** ERCOT's power plants and transmission lines, grouped into 8 zones.
- **Demand:** NREL's Electrification Futures Study (2050, reference case).
- **Wind and solar:** GODEEEP weather data for 2050.
- **Costs:** NREL's Annual Technology Baseline (2050, moderate case).

## Our corrections

`corrections.py` holds the only change this repo makes to PyPSA-USA's network:

- **Panhandle corridors.** ERCOT's Panhandle substations sit in ReEDS zone p48, which ReEDS treats as SPP. ReEDS therefore has no p48 to ERCOT transfer limit, and PyPSA-USA leaves the zone as an island with about 4 GW of wind. We add links from p48 to p60 (1.5 GW) and p63 (3.4 GW). Their capacity is PyPSA-USA's own physical line ratings times its `s_max_pu` (0.7). Their length and build cost come from the ReEDS cost file PyPSA-USA already uses.

## Setup

PyPSA-USA lives inside this repo, in `pypsa-usa/` (git-ignored). This repo has no environment of its own. It uses PyPSA-USA's, which is managed with [uv](https://docs.astral.sh/uv/).

From the repo folder:

```bash
git clone https://github.com/PyPSA/pypsa-usa.git pypsa-usa
cd pypsa-usa
uv venv --python 3.11 --prompt pypsa-usa
uv sync                                    # PyPSA-USA's packages
uv pip install ipykernel nbconvert         # lets Jupyter / VS Code run the notebook
uv run python -m ipykernel install --user --name pypsa-usa --display-name "pypsa-usa (3.11)"
```

Run `uv pip install ipykernel nbconvert` again after any later `uv sync`, because `uv sync` removes packages PyPSA-USA doesn't list.

## Using This Repo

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

## What's in Here

| File | What it is |
|---|---|
| `analysis.ipynb` | The main analysis: maps, technology ranges, transmission, emissions |
| `pypsa_usa.py` | Loads PyPSA-USA's network and applies its constraints |
| `corrections.py` | Our one correction to PyPSA-USA's network (Panhandle corridors) |
| `model.py` | Least-cost and MGA solves, result summaries, saved-run cache |
| `plots.py` | Colors, the Texas map, and chart helpers |
| `config/config.ercot.yaml` | The PyPSA-USA settings not in the notebook: run name, `simpl`, solver |
| `config/notebook_settings.yaml` | Written by the notebook from its PyPSA-USA settings cell (don't edit by hand) |
| `pypsa-usa/` | The PyPSA-USA clone, with its data and its uv environment (not committed) |
| `data/` | Map outlines of Texas and the 8 zones |
| `scripts/export_pypsa_usa.py` | Regenerates the map outlines from PyPSA-USA |
| `results/` | Saved model runs (safe to delete) |
