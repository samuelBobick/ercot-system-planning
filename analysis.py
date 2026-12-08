"""ERCOT system planning analysis (script version of analysis.ipynb).

    python analysis.py --mode light                       # everything, in one process
    python analysis.py --mode hourly --build-only         # build PyPSA-USA's network only
    python analysis.py --mode hourly --stage single --task 3 --ntasks 20   # one worker's share of solves
    python analysis.py --mode hourly --stage directions --task 3 --ntasks 20
    python analysis.py --mode hourly --run-name ptc-on    # solve whatever isn't cached, save figures and tables

Every solve is cached in results/<mode>/cache/ (see model.Study), so workers can split the solves across a
Slurm array and a final run without --stage only redraws. Each final run writes its own folder,
results/<mode>/runs/<run-name>/ (default name: the date and time), with figures/, tables/, report.md and
run_settings.yaml (every setting, the network, and the git commits it used). An existing run folder is
never overwritten unless you pass --overwrite. results/<mode>/runs/index.md lists all runs.

Run modes:
- "light" uses PyPSA-USA's time segmentation (30 segments), which merges hours with similar demand
  and weather into one step. Runs in a few minutes on a laptop.
- "full" uses PyPSA-USA's default time resolution (3-hour steps), on Sherlock.
- "hourly" uses PyPSA-USA's native hourly resolution (8,760 steps), ~3x the size of "full", on Sherlock.
  The published run uses hourly.
"""
import argparse
import os; os.environ["TQDM_DISABLE"] = "1"
import logging, warnings
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import subprocess
import yaml
from datetime import datetime
from pypsa.optimization.mga import generate_directions_halton

from pypsa_usa import PyPSAUSA, build_network
import corrections, model
from model import Study, group, new_candidates, corridors, corridor_table
from plots import (COLORS, existing_transfer_gw, grid_pair, capacity_bars, tech_ranges, zone_builds, label,
                   slack_sweep, corridor_ranges, builds_comparison, corridor_label, near_opt_space, zone_of)

logging.disable(logging.WARNING); warnings.filterwarnings("ignore")
pd.set_option("display.max_colwidth", 120)

# ===================== RUN SETTINGS =====================
PYPSA_USA = Path("pypsa-usa/workflow")
TIME_OPTS = {"light": "REM-30seg", "full": "REM-3h", "hourly": "REM"}  # PyPSA-USA opts: 30 segments, 3-hour steps, native hourly
TRANSMISSION = "vopt"                    # PyPSA-USA ll: "vopt" lets corridors expand; "v1.0" freezes them

# light: HiGHS (no license needed). full: Gurobi with PyPSA-USA's own gurobi-default options (barrier, no
# crossover, 8 threads) -- HiGHS takes 2.5+ hours per full-mode solve, Gurobi ~4 min. On Sherlock, Gurobi's
# license comes from the module: `ml math gurobi/11.0.2` (Stanford token server).
SOLVER = {"light": dict(solver_name="highs", log_to_console=False),
          "full": dict(solver_name="gurobi", **yaml.safe_load(open(Path(__file__).resolve().parent / PYPSA_USA / "repo_data/config/config.default.yaml"))
                       ["solving"]["solver_options"]["gurobi-default"])}
SOLVER["hourly"] = SOLVER["full"]        # hourly: same Gurobi settings, ~3x the model size of full

# TODO: check out lit review, slack should likely be VERY low
MAIN_SLACK = 0.05                        # slack for main result (research question: 5%); --main-slack overrides
SLACKS     = [0.0001, 0.001, 0.0025, 0.005, 0.01, 0.03, 0.05]   # sweep of slacks (section 3)

# Scenario assumptions applied by corrections.py on top of PyPSA-USA (see its docstring).
# They're recorded in each run's run_settings.yaml and are part of the solve-cache key.
SCENARIO = {
    "tx_capex_multiplier": 1.0,          # new-transmission capital cost = ReEDS corridor cost x this (1.0 = ReEDS as is)
    "tx_fom": 0.015,                     # transmission fixed O&M, fraction of capital cost per year (ReEDS, DEA: 1.5%)
    "itc_rate": 0.30,                    # investment tax credit for itc_technologies (sec. 48E base 30%; 0 = none)
    "itc_technologies": [f"{h}hr_battery_storage" for h in (2, 4, 6, 8, 10)] + ["EGS"],   # batteries and EGS only
    # existing-fleet lifetimes, years (CCGT/OCGT/steam/coal/oil applied per plant). NREL ATB 2024 technical life;
    # gas/oil steam turbines from ReEDS. None = PyPSA-USA's merged units and lifetimes (gas 55, coal 70).
    "lifetimes": {"onwind": 30, "solar": 30, "battery": 15, "CCGT": 30, "OCGT": 30, "coal": 30, "nuclear": 60,
                  "gas_steam": 50, "oil": 50, "biomass": 45, "hydro": 100},
    # planning reserve margin, fraction (None = off): PyPSA-USA's energy-backed ERM constraint, every snapshot,
    # Texas-wide. 10% ~ ERCOT's market-equilibrium reserve margin (Brattle/Astrape 2018: 10.25%)
    "prm": 0.10,
}

FOCUSES = ["transmission", "battery", "EGS"]   # section 3 is drawn for each of these
N_DIRECTIONS = 60                        # section 5: directions through the near-optimal space
# ========================================================

# ===================== PYPSA-USA SETTINGS =====================
# There are many more settings in config/config.ercot.yaml. These are the main ones we will want to change.
PYPSA_USA_BASE_SETTINGS = {
    # network: run name, topology and clusters come from NETWORKS below (--network)
    "scenario": {
        "interconnect":      ["texas"],      # usa | texas | western | eastern (default: western)
        # By default, PyPSA has planning horizons set to (2030, 2040, 2050)
        # At each solve, it uses that year's technology/fuel costs and load
        # Right now, we are just solving once at 2050, need to figure out is this is the right thing to do
        "planning_horizons": [2050],         # any of 2018-2023 (historical) | 2030 | 2040 | 2050 (default: 2030, 2040, 2050)
        # "Clusters" means that all TX substations are clustered into 8 loads, and those loads are connected with transmission lines
        "clusters":          [24],           # number of model nodes: set by NETWORKS below
    },
    "electricity": {
        "demand": {
            # Currently using NLR's Electrification Futures Study https://data.nlr.gov/submissions/126
            "profile": "efs",                # efs | eia | eer | servm (California only) (default: efs)
            "scenario": {"efs_case": "reference",    # reference | medium | high (default: reference)
                         "efs_speed": "moderate"},   # slow | moderate | rapid (default: moderate)
        },
        # Economic: means you can retire early if it's objective-suboptimal. Technical means you must keep the plant to retirement
        "retirement": "economic",            # economic | technical (default: economic)
        "honor_planned_retirements": True,   # retire units at their EIA planned dates: True | False (default: True)
        "extendable_carriers": {             # technologies the model is allowed to build
            # not offered: offwind_floating, CCGT-95CCS (gas with CCS), coal (no new coal), hydrogen_ct
            "Generator": ["solar", "onwind", "OCGT", "CCGT", "nuclear",
                          "SMR",             # small modular reactor (ATB "Nuclear - Small"), buildable in every zone
                          "EGS"],            # EGS = enhanced geothermal system
            "StorageUnit": ["2hr_battery_storage", "4hr_battery_storage", "6hr_battery_storage",   # every duration ATB has costs for
                            "8hr_battery_storage", "10hr_battery_storage"],   # Xhr_battery_storage, X = 2..10 (default: 4hr, 8hr)
        },
    },
    # Climate future scenario affects renewable generation
    "renewable_scenarios": ["rcp85cooler"],  # GODEEEP climate: historical (data on Sherlock only) | rcp45cooler | rcp45hotter | rcp85cooler | rcp85hotter (default: rcp85cooler)
    # Currently using NLR annual technology baseline https://atb.nlr.gov/
    "costs": {
        "atb": {"scenario": "Advanced",      # NREL ATB: Advanced | Moderate | Conservative (default: Moderate)
                "model_case": "Market"},     # Market | R&D (default: Market)
        "aeo": {"scenario": "reference"},    # EIA AEO fuel prices: reference | high | low (default: reference)
        "social_discount_rate": 0.02,        # fraction (default: 0.02)
        # TODO: what federal policies do we want to assume given IRA + BBB + future?
        "ptc_modifier": {"onwind": 0, "biomass": 0},   # production tax credit, $/MWh per technology (default: same)
        # Keep at 0 for batteries and EGS: their ITC is SCENARIO["itc_rate"] above (applied to investment only)
        "itc_modifier": {t: 0 for t in [                    # investment tax credit, fraction of capex per technology (default: 0.3 for each of these)
            "solar", "offwind", "offwind_floating", "EGS", "geothermal", "SMR", "nuclear", "hydro",
            "2hr_battery_storage", "4hr_battery_storage", "6hr_battery_storage", "8hr_battery_storage",
            "10hr_battery_storage", "8hr_PHS", "10hr_PHS", "12hr_PHS"]},
    },
    "lines": {"max_extension": 20000},       # MW each line may grow beyond today's capacity (default: 20000)
    "links": {"max_extension": 20000},       # same, for DC links (default: 20000)
}
# Model networks (--network). Each is its own PyPSA-USA run folder (resources/<run>/).
NETWORKS = {
    # PyPSA-USA's TAMU synthetic grid (physical AC lines), k-means clustered to 24 nodes inside the ReEDS zones
    # lines rebuilt and calibrated by corrections.rebuild_tamu_lines
    "24node": {"run": {"name": "ercot_tamu24"}, "model_topology": {"transmission_network": "tamu"}, "clusters": [24]},
    # the 8 ReEDS zones with ReEDS transfer limits (config.ercot.yaml: run "ercot", transmission_network reeds)
    "8zone": {"clusters": [8]},
}
NETWORK = "8zone"                        # default network (the published run)


def network_settings(name):
    """PYPSA_USA_SETTINGS for one of NETWORKS (the 8-zone settings are exactly those it was built with)."""
    net = dict(NETWORKS[name])
    clusters = net.pop("clusters")
    base = PYPSA_USA_BASE_SETTINGS
    return {**net, **base, "scenario": {**base["scenario"], "clusters": clusters}}


PYPSA_USA_SETTINGS = network_settings(NETWORK)   # what's built and run (main() switches it with --network)
# ==============================================================

FOCUS_SPECS = {   # section 3: MGA target, axis label, value of a result, color
    "transmission": ("tx", "New transmission (TW-km)", lambda r: r["tx_twkm"], "#2a78d6"),
    "battery": ("tech:battery", "New battery (GW)", lambda r: r["new"]["battery"], COLORS["battery"]),
    "EGS": ("tech:EGS", "New EGS (GW)", lambda r: r["new_by_carrier"].get("EGS", 0), COLORS["geothermal"]),
}
AXES = {"EGS (GW)": "tech:EGS",                # clean firm: EGS only for now
        "battery (GW)": "tech:battery",        # new battery power, all durations
        "transmission (TW-km)": "tx"}          # new transmission


def new_techs(net):
    cand_g, _ = new_candidates(net)
    return sorted(net.generators.loc[cand_g, "carrier"].unique().tolist()) + ["battery"]


def new_of(r, t):
    return r["new"]["battery"] if t == "battery" else r["new_by_carrier"].get(t, 0)


def coords(r):
    return pd.Series({"EGS (GW)": r["new_by_carrier"].get("EGS", 0), "battery (GW)": r["new"]["battery"],
                      "transmission (TW-km)": r["tx_twkm"]})


def single_runs(net):
    """Every (target, sense, slack) MGA run that sections 2-5 need, deduplicated, in a stable order."""
    runs = [(f"tech:{t}", s, MAIN_SLACK) for t in new_techs(net) for s in ("min", "max")]
    runs += [("tx", s, MAIN_SLACK) for s in ("min", "max")]
    runs += [(FOCUS_SPECS[f][0], s, x) for f in FOCUSES for x in SLACKS for s in ("min", "max")]
    runs += [(f"corridor:{k}", s, MAIN_SLACK) for k in corridors(net) for s in ("min", "max")]
    runs += [(t, s, MAIN_SLACK) for t in AXES.values() for s in ("min", "max")]
    return list(dict.fromkeys(runs))


def directions(study):
    """Section 5 directions, scaled by each axis's single-axis maximum (needs those runs cached)."""
    scale = {a: coords(study.run(t, "max", MAIN_SLACK))[a] for a, t in AXES.items()}
    return generate_directions_halton(list(AXES), N_DIRECTIONS, seed=0).to_dict("records"), scale


def git_version(path="."):
    """Short HEAD hash of the repo at `path`, with '-dirty' if tracked files outside results/ have uncommitted changes."""
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=path, capture_output=True, text=True).stdout.strip()
        status = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=path,
                                capture_output=True, text=True).stdout.splitlines()
        dirty = [l for l in status if not l[3:].startswith("results/")]     # run outputs don't count
        return sha + ("-dirty" if dirty else "")
    except OSError:
        return "unknown"


def network_relpath(path):
    """The network file as pypsa-usa/workflow/resources/..., also where resources/ links elsewhere (e.g. $SCRATCH)."""
    parts = Path(path).parts
    return str(PYPSA_USA / Path(*parts[len(parts) - 1 - parts[::-1].index("resources"):]))


def run_settings(mode, usa, run_name):
    """Everything that defines a run, saved next to its results."""
    return {"run": run_name, "date": datetime.now().isoformat(timespec="seconds"), "mode": mode,
            "time_resolution": TIME_OPTS[mode], "transmission": TRANSMISSION, "solver": SOLVER[mode],
            "main_slack": MAIN_SLACK, "slacks": SLACKS, "focuses": FOCUSES, "n_directions": N_DIRECTIONS,
            "network": network_relpath(usa.path), "scenario": {**corrections.NO_SCENARIO, **(SCENARIO or {})},
            "data_fixes": corrections.data_fix_settings(), "corrections": corrections.VERSION,
            "summary": model.SUMMARY_VERSION, "repo_version": git_version(), "pypsa_usa_version": git_version(PYPSA_USA),
            "network_choice": NETWORK, "pypsa_usa_settings": PYPSA_USA_SETTINGS}


class Report:
    """Saves figures and tables to one run's folder and collects the tables in report.md."""

    def __init__(self, out, overwrite=False):
        self.out = Path(out)
        if (self.out / "report.md").exists() and not overwrite:
            raise SystemExit(f"{self.out} already has a report; pick another --run-name or pass --overwrite")
        (self.out / "figures").mkdir(parents=True, exist_ok=True)
        (self.out / "tables").mkdir(parents=True, exist_ok=True)
        self.md = []

    def heading(self, text):
        self.md.append(f"\n## {text}\n")
        print(f"\n=== {text}")

    def text(self, text):
        self.md.append(text + "\n")
        print(text)

    def fig(self, name, fig=None):
        fig = fig or plt.gcf()
        path = self.out / "figures" / f"{name}.png"
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        self.md.append(f"![{name}](figures/{name}.png)\n")

    def table(self, name, df):
        df.to_csv(self.out / "tables" / f"{name}.csv")
        self.md.append(f"`tables/{name}.csv`\n\n```\n{df.to_string()}\n```\n")
        print(df.to_string())

    def save(self, title, settings):
        header = (f"# {title}\n\nRun `{settings['run']}`, {settings['date']}: {settings['time_resolution']}, "
                  f"solver {settings['solver']['solver_name']}, main slack {100 * settings['main_slack']:.2g}%, "
                  f"repo {settings['repo_version']}, PyPSA-USA {settings['pypsa_usa_version']}. "
                  f"All settings: [run_settings.yaml](run_settings.yaml)\n")
        (self.out / "report.md").write_text(header + "\n".join(self.md))
        (self.out / "run_settings.yaml").write_text(yaml.safe_dump(settings, sort_keys=False))


def add_to_index(runs_dir, settings, lc):
    """One line per run in runs/index.md, newest last."""
    index = runs_dir / "index.md"
    if not index.exists():
        index.write_text("# Runs\n\n| run | date | repo | least cost ($bn/yr) | CO2 (Mt/yr) | new transmission (TW-km) |\n"
                         "|---|---|---|---|---|---|\n")
    with open(index, "a") as f:
        f.write(f"| [{settings['run']}]({settings['run']}/report.md) | {settings['date']} | {settings['repo_version']} "
                f"| {lc['cost']:.2f} | {lc['co2']:.1f} | {lc['tx_twkm']:.2f} |\n")


def analysis(study, usa, mode, run_name, overwrite=False):
    net = study.net
    runs_dir = Path("results") / mode / "runs"
    rep = Report(runs_dir / run_name, overwrite)
    settings = run_settings(mode, usa, run_name)

    rep.heading("New-build costs (PyPSA-USA / NREL ATB)")
    rep.table("00_costs", usa.costs_table())

    # ---------- 1. Least-cost 2050 system ----------
    rep.heading("1. Least-cost 2050 system")
    lc = study.run()
    rep.fig("01_least_cost_grid", grid_pair(
        net, (existing_transfer_gw(net), "#a3a29b", "Existing transfer limits (GW)"),
        (lc["tx"], "#2a78d6", "Least-cost new transmission")))
    rep.fig("01_least_cost_capacity", capacity_bars(lc))
    rep.text(f"Total cost ${lc['cost']:.2f} bn/yr, CO2 {lc['co2']:.1f} Mt/yr")
    rep.table("01_least_cost_capacity", pd.DataFrame({
        "today (GW)": lc["existing"], "retired by age (GW)": lc["retired_age"],
        "retired economically (GW)": lc["retired_economic"], "kept (GW)": lc["kept"], "new (GW)": lc["new"],
        "2050 total (GW)": lc["kept"] + lc["new"]}).round(1))
    rep.text("Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. "
             "Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).")
    rep.fig("01_least_cost_zone_builds", zone_builds(lc["new_by_zone"]))
    zones = lc["new_by_zone"].loc[:, lc["new_by_zone"].sum() > 0.05].rename(index=label)
    rep.table("01_least_cost_zone_builds", zones.assign(total=zones.sum(axis=1)).round(2))
    if len(net.buses) > len(set(map(zone_of, net.buses.index))):      # several nodes per zone (TAMU network)
        by_zone = lc["new_by_zone"].groupby(lambda b: label(zone_of(b))).sum()
        by_zone = by_zone.loc[:, by_zone.sum() > 0.05]
        rep.table("01_least_cost_builds_per_zone", by_zone.assign(total=by_zone.sum(axis=1)).round(2))
        t = corridor_table(net)
        kind = pd.Series(["within a zone" if zone_of(a) == zone_of(b) else "between zones"
                          for a, b in zip(t.bus0, t.bus1)], index=t.index)
        rep.table("01_least_cost_tx_by_kind", pd.DataFrame({
            "existing (GW, usable)": (t.mw / 1e3).groupby(kind).sum(),
            "new (GW)": lc["tx"].groupby(kind).sum(),
            "new (TW-km)": (lc["tx"] * t.length / 1e3).groupby(kind).sum()}).round(2))

    # ---------- 2. Technology and transmission ranges ----------
    rep.heading(f"2. Technology and transmission ranges within {100 * MAIN_SLACK:.2g}% of least cost (MGA)")
    techs = new_techs(net)
    rng = pd.DataFrame({t: [new_of(study.run(f"tech:{t}", s, MAIN_SLACK), t) for s in ("min", "max")] for t in techs},
                       index=["min", "max"]).T
    tx_rng = [study.run("tx", s, MAIN_SLACK)["tx_twkm"] for s in ("min", "max")]
    rep.fig("02_tech_ranges", tech_ranges(rng, tx_rng, [new_of(lc, t) for t in techs], lc["tx_twkm"], techs,
                                          [COLORS[group(t)] for t in techs], MAIN_SLACK))
    rep.table("02_tech_ranges", pd.concat([rng.round(1), pd.DataFrame([tx_rng], index=["transmission (TW-km)"],
                                                                      columns=["min", "max"]).round(1)]))

    # ---------- 3. Near-optimal amounts of transmission / battery / EGS, and their substitutes ----------
    builds = {"least cost": lc["new"]}
    for focus in FOCUSES:
        target, quantity, value, color = FOCUS_SPECS[focus]
        rep.heading(f"3. How much {focus} is near-optimal, and what substitutes for it?")
        lo = [value(lc)] + [value(study.run(target, "min", s)) for s in SLACKS]
        hi = [value(lc)] + [value(study.run(target, "max", s)) for s in SLACKS]
        rep.fig(f"03_{focus}_slack_sweep", slack_sweep([0] + [100 * s for s in SLACKS], lo, hi, quantity, color))
        rep.table(f"03_{focus}_slack_sweep", pd.DataFrame({"min": lo, "max": hi},
                                                          index=pd.Index([0] + [100 * s for s in SLACKS], name="slack (%)")).round(3))
        f_min, f_max = study.run(target, "min", MAIN_SLACK), study.run(target, "max", MAIN_SLACK)
        rep.fig(f"03_{focus}_grid", grid_pair(
            net, (f_min["tx"], "#2a78d6", f"New transmission, min {focus} at {100 * MAIN_SLACK:.2g}%: {f_min['tx_twkm']:.1f} TW-km"),
            (f_max["tx"], "#2a78d6", f"New transmission, max {focus} at {100 * MAIN_SLACK:.2g}%: {f_max['tx_twkm']:.1f} TW-km")))
        cases = pd.DataFrame({"least cost": lc["new"], f"min {focus}": f_min["new"], f"max {focus}": f_max["new"]}).T
        builds[f"min {focus}"], builds[f"max {focus}"] = f_min["new"], f_max["new"]
        rep.table(f"03_{focus}_builds",
                  cases.loc[:, cases.sum() > 0.05]
                  .assign(**{"transmission (TW-km)": [lc["tx_twkm"], f_min["tx_twkm"], f_max["tx_twkm"]]}).round(2))
    rep.heading(f"3. New capacity in each case (at {100 * MAIN_SLACK:.2g}% slack)")
    rep.fig("03_builds", builds_comparison(pd.DataFrame(builds).T, MAIN_SLACK))

    # ---------- 4. Corridors ----------
    rep.heading(f"4. Which corridors are always worth expanding? (at {100 * MAIN_SLACK:.2g}% slack)")
    K = corridors(net)
    corr_rng = pd.DataFrame({k: [study.run(f"corridor:{k}", s, MAIN_SLACK)["tx"][k] for s in ("min", "max")] for k in K},
                            index=["min", "max"]).T
    corr_rng["least cost"] = lc["tx"]
    corr_rng = corr_rng.sort_values("max", ascending=False)
    rep.fig("04_corridor_ranges", corridor_ranges(corr_rng, MAIN_SLACK))
    rep.table("04_corridor_ranges", corr_rng.rename(index=corridor_label).round(2))

    # ---------- 5. Trade-off between transmission, storage and clean firm ----------
    rep.heading(f"5. Trade-off between transmission, storage and clean firm (at {100 * MAIN_SLACK:.2g}% slack)")
    axis_runs = {(a, s): coords(study.run(t, s, MAIN_SLACK)) for a, t in AXES.items() for s in ("min", "max")}
    dirs, scale = directions(study)
    pts = pd.DataFrame([coords(study.run_direction(AXES, d, scale, MAIN_SLACK)) for d in dirs]
                       + list(axis_runs.values()), columns=list(AXES))
    rep.fig("05_near_opt_space", near_opt_space(pts, coords(lc), MAIN_SLACK))
    pts.to_csv(rep.out / "tables" / "05_near_opt_points.csv")
    rep.table("05_near_opt_space", pd.DataFrame({"least cost": coords(lc), "min": pts.min(), "max": pts.max()}).round(2))

    rep.save(f"ERCOT system planning: {mode} mode ({TIME_OPTS[mode]})", settings)
    add_to_index(runs_dir, settings, lc)
    print(f"\nSaved figures and tables to {rep.out}/")


def main():
    global MAIN_SLACK, NETWORK, PYPSA_USA_SETTINGS
    matplotlib.use("Agg")                # files only (set here, so the notebook can import this module)
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mode", choices=list(TIME_OPTS), default="light")
    p.add_argument("--build-only", action="store_true", help="build PyPSA-USA's network and stop")
    p.add_argument("--stage", choices=["single", "directions"], help="solve this worker's share of one stage's runs")
    p.add_argument("--task", type=int, default=0)
    p.add_argument("--task-from-array", action="store_true", help="take --task from $SLURM_ARRAY_TASK_ID")
    p.add_argument("--ntasks", type=int, default=1)
    p.add_argument("--cores", type=int, default=4, help="Snakemake cores for the network build")
    p.add_argument("--network", choices=list(NETWORKS), default=NETWORK, help=f"model network (default: {NETWORK})")
    p.add_argument("--main-slack", type=float, help=f"slack for sections 2, 4 and 5 (default MAIN_SLACK = {MAIN_SLACK})")
    p.add_argument("--run-name", default=datetime.now().strftime("%Y-%m-%d_%H%M"),
                   help="folder name under results/<mode>/runs/ (default: date and time)")
    p.add_argument("--overwrite", action="store_true", help="replace an existing run folder's report")
    a = p.parse_args()
    if a.main_slack is not None:
        MAIN_SLACK = a.main_slack
    if a.network != NETWORK:
        NETWORK, PYPSA_USA_SETTINGS = a.network, network_settings(a.network)
    if a.task_from_array:
        a.task = int(os.environ["SLURM_ARRAY_TASK_ID"])

    os.chdir(Path(__file__).resolve().parent)
    path = build_network(PYPSA_USA, PYPSA_USA_SETTINGS, TRANSMISSION, TIME_OPTS[a.mode], cores=a.cores,
                         build=a.stage is None)   # workers use the network the build step made
    if a.build_only:
        return
    usa = PyPSAUSA(PYPSA_USA, path, SCENARIO)
    study = Study(usa, SOLVER[a.mode], Path("results") / a.mode / "cache")

    if a.stage == "single":
        study.run()
        for target, sense, slack in single_runs(study.net)[a.task::a.ntasks]:
            print("solving", target, sense, slack, flush=True)
            study.run(target, sense, slack)
    elif a.stage == "directions":
        dirs, scale = directions(study)
        for d in dirs[a.task::a.ntasks]:
            print("solving direction", d, flush=True)
            study.run_direction(AXES, d, scale, MAIN_SLACK)
    else:
        analysis(study, usa, a.mode, a.run_name, a.overwrite)


if __name__ == "__main__":
    main()
