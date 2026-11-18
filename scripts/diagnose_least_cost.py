"""Diagnostics for the least-cost solution in light and full mode: demand, peaks, dispatch, retirements.

    python scripts/diagnose_least_cost.py [name]   # inside a job (`ml math gurobi/11.0.2`); name defaults to date/time

Solves least cost for each mode (light: HiGHS, as in the notebook; full: Gurobi), saves the solved networks to
$SCRATCH/ercot-system-planning/solved/, and writes results/diagnostics/<name>.md (never overwritten).
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.chdir(Path(__file__).resolve().parents[1])
from datetime import datetime

import analysis as a
from model import Study, new_candidates
from pypsa_usa import PyPSAUSA, build_network

OUT = Path("results/diagnostics"); OUT.mkdir(parents=True, exist_ok=True)
NAME = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("%Y-%m-%d_%H%M")
assert not (OUT / f"{NAME}.md").exists(), f"{OUT / NAME}.md exists; pick another name"
SOLVED = Path(os.environ["SCRATCH"]) / "ercot-system-planning/solved"; SOLVED.mkdir(parents=True, exist_ok=True)
md = []


def say(text=""):
    print(text, flush=True); md.append(text)


def table(df):
    say("```\n" + df.to_string() + "\n```")


def diagnose(mode):
    path = build_network(a.PYPSA_USA, a.PYPSA_USA_SETTINGS, a.TRANSMISSION, a.TIME_OPTS[mode], build=(mode == "light"))
    study = Study(PyPSAUSA(a.PYPSA_USA, path, a.SCENARIO), a.SOLVER[mode], Path("results") / mode / "cache")
    n = study.base()
    n.export_to_netcdf(SOLVED / f"least_cost_{mode}_{NAME}.nc")
    g, s = n.generators, n.storage_units
    w = n.snapshot_weightings.generators
    hours = w.sum()
    say(f"\n## {mode} mode ({a.TIME_OPTS[mode]}): {len(n.snapshots)} snapshots covering {hours:.0f} h")
    say(f"Total system cost ${n.total_cost / 1e9:.2f} bn/yr")

    load = n.loads_t.p_set.sum(axis=1)
    say(f"Demand: {(load * w).sum() / 1e6:.0f} TWh/yr, peak {load.max() / 1e3:.1f} GW, "
        f"mean {(load * w).sum() / hours / 1e3:.1f} GW, min {load.min() / 1e3:.1f} GW")

    # dispatch and capacity by carrier, counting only plants in service in the model year
    active = n.components["Generator"].get_active_assets(n.investment_periods[-1])
    ga = g[active]
    p = n.generators_t.p
    gen = p.mul(w, axis=0).sum().groupby(g.carrier).sum() / 1e6
    cap = ga.p_nom_opt.groupby(ga.carrier).sum() / 1e3
    pmax = n.generators_t.p_max_pu.reindex(columns=ga.index).fillna(ga.p_max_pu)
    avail_mwh = (pmax * ga.p_nom_opt).mul(w, axis=0).sum().groupby(ga.carrier).sum()
    df = pd.DataFrame({"capacity in service (GW)": cap, "generation (TWh)": gen,
                       "capacity factor": gen * 1e6 / (cap * 1e3 * hours).replace(0, np.nan),
                       "curtailment (%)": 100 * (1 - gen * 1e6 / avail_mwh.replace(0, np.nan))})
    df.loc["storage (net discharge)"] = [s.p_nom_opt.sum() / 1e3, (n.storage_units_t.p.mul(w, axis=0).sum().sum()) / 1e6,
                                         np.nan, np.nan]
    say("\nCapacity and dispatch by carrier:"); table(df.round(3).sort_values("generation (TWh)", ascending=False))

    # existing vs kept vs new, with cost parameters: why plants retire or get built
    new_g, _ = new_candidates(n)
    g2 = g.assign(kind=np.where(g.index.isin(new_g), "new", "existing"), active=active)
    cols = g2.groupby(["carrier", "kind"]).apply(lambda d: pd.Series({
        "units": len(d),
        "p_nom (GW)": d.p_nom.sum() / 1e3,
        "past lifetime (GW)": d.p_nom[~d.active].sum() / 1e3,
        "p_nom_opt (GW)": d.p_nom_opt.sum() / 1e3,
        "capital/FOM ($/MW-yr, cap-weighted)": np.average(d.capital_cost, weights=d.p_nom_opt.clip(lower=1e-3) if d.p_nom_opt.sum() > 1 else None),
        "marginal ($/MWh, mean)": d.marginal_cost.mean() if "marginal_cost" in d else np.nan,
        "extendable": d.p_nom_extendable.mean(),
    }))
    say("\nExisting vs new generators (existing extendable units can retire economically; capital_cost is their FOM):")
    table(cols.round(2))

    # peakers: how often does new OCGT run, and what does the top of the net-load curve look like?
    for carrier in ["OCGT", "CCGT"]:
        idx = g2.index[(g2.carrier == carrier) & g2.active]
        if not len(idx):
            continue
        out = p[idx].sum(axis=1)
        c = g2.loc[idx, "p_nom_opt"].sum()
        on = w[out > 0.01 * c].sum()
        say(f"\n{carrier} (units in service, {c / 1e3:.1f} GW): runs >1% of capacity in {on:.0f} h/yr; "
            f"output above 50% of capacity in {w[out > 0.5 * c].sum():.0f} h/yr; max output {out.max() / 1e3:.1f} GW")
    vre = p[g.index[g.carrier.isin(["onwind", "offwind_floating", "solar"])]].sum(axis=1)
    net = load - vre
    top = net.sort_values(ascending=False).head(10).index
    by = p.T.groupby(g.carrier).sum().T
    peak_table = pd.DataFrame({"load (GW)": load[top] / 1e3, "wind+solar (GW)": vre[top] / 1e3,
                               "net load (GW)": net[top] / 1e3,
                               "OCGT (GW)": by.get("OCGT", 0)[top] / 1e3, "CCGT (GW)": by.get("CCGT", 0)[top] / 1e3,
                               "storage (GW)": n.storage_units_t.p.sum(axis=1)[top] / 1e3,
                               "hours represented": w[top]})
    say("\nTop-10 net-load snapshots:"); table(peak_table.round(1))
    price = n.buses_t.marginal_price.mul(w, axis=0).sum() / hours
    say(f"\nLoad-weighted mean price ${(n.buses_t.marginal_price.mul(n.loads_t.p_set.T.groupby(n.loads.bus).sum().T, fill_value=0).mul(w, axis=0).sum().sum() / (load * w).sum()):.1f}/MWh; "
        f"max snapshot price ${n.buses_t.marginal_price.max().max():,.0f}/MWh")
    return n


for mode in ["light", "full"]:
    diagnose(mode)
(OUT / f"{NAME}.md").write_text(f"# Least-cost diagnostics ({NAME})\n" + "\n".join(md))
print("wrote", OUT / f"{NAME}.md")
