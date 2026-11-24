"""Least cost at several time resolutions, side by side (solve time, cost, CO2, new capacity by technology and zone).

    python scripts/compare_resolution.py full hourly [--name NAME]   # inside a job (`ml math gurobi/11.0.2`)

Uses (and fills) each mode's solve cache, so a later MGA run of that mode reuses the least-cost solve.
Writes results/diagnostics/<name>.md (never overwritten).
"""
import argparse, os, resource, sys, time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.chdir(Path(__file__).resolve().parents[1])
import pandas as pd
import analysis as a
from model import Study
from plots import corridor_label, label
from pypsa_usa import PyPSAUSA, build_network

p = argparse.ArgumentParser(); p.add_argument("modes", nargs="+"); p.add_argument("--name", default=datetime.now().strftime("%Y-%m-%d_%H%M") + "_resolution")
args = p.parse_args()
out = Path("results/diagnostics"); out.mkdir(parents=True, exist_ok=True)
assert not (out / f"{args.name}.md").exists(), "pick another --name"
rows, zones, corr, md = {}, {}, {}, [f"# Least cost by time resolution ({args.name})\n"]
for mode in args.modes:
    path = build_network(a.PYPSA_USA, a.PYPSA_USA_SETTINGS, a.TRANSMISSION, a.TIME_OPTS[mode], build=False)
    assert path.exists(), f"build the {mode} network first: analysis.py --mode {mode} --build-only"
    st = Study(PyPSAUSA(a.PYPSA_USA, path, a.SCENARIO), a.SOLVER[mode], Path("results") / mode / "cache")
    t = time.time(); lc = st.run(); dt = time.time() - t
    print(f"{mode}: {dt / 60:.1f} min, ${lc['cost']:.2f} bn/yr, {lc['co2']:.1f} Mt", flush=True)
    rows[f"{mode} ({a.TIME_OPTS[mode]})"] = pd.concat([pd.Series({"solve+build (min)": dt / 60, "cost ($bn/yr)": lc["cost"],
                                                                  "CO2 (Mt/yr)": lc["co2"], "new transmission (TW-km)": lc["tx_twkm"]}),
                                                       lc["new"].add_prefix("new "), lc["kept"].add_prefix("kept ")])
    zones[mode] = lc["new_by_zone"].sum(axis=1).rename(index=label)
    corr[mode] = lc["tx"].rename(index=corridor_label)
t = pd.DataFrame(rows).round(2)
z = pd.DataFrame(zones).round(2)
c = pd.DataFrame(corr).round(2)
c = c[c.abs().sum(axis=1) > 0.005]
print(t.to_string()); print(z.to_string()); print(c.to_string())
md += ["```\n" + t.to_string() + "\n```\n", "New capacity by zone (GW):\n", "```\n" + z.to_string() + "\n```\n",
       "New transmission by corridor (GW):\n", "```\n" + (c.to_string() if len(c) else "none") + "\n```\n",
       f"Peak memory of this process: {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.1f} GB\n"]
(out / f"{args.name}.md").write_text("\n".join(md))
print("wrote", out / f"{args.name}.md")
