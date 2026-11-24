"""Connection to PyPSA-USA: build its network, load it, and apply its own constraints.

Nothing in this file is a modeling choice. The network, its data and its constraints
all come from PyPSA-USA; this file only runs PyPSA-USA's workflow and calls its code.
Our own corrections to the network live in corrections.py and are applied on load.
"""
import copy
import corrections
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pypsa
import yaml

REPO = Path(__file__).resolve().parent
STUDY_CONFIG = REPO / "config/config.ercot.yaml"           # hand-written: the few settings not in the notebook
NOTEBOOK_CONFIG = REPO / "config/notebook_settings.yaml"   # written by build_network() from the notebook
HEADER = ("# Written by analysis.ipynb (PyPSA-USA settings cell). Edit the notebook, not this file.\n"
          "# Layered on top of PyPSA-USA's default config and config.ercot.yaml.\n")


def build_network(workflow, settings, ll, opts, cores=4, build=True):
    """Build (or reuse) PyPSA-USA's network for `settings` and return its path.

    Writes `settings` to config/notebook_settings.yaml and runs PyPSA-USA's Snakemake on top of
    PyPSA-USA's default config and config.ercot.yaml. Unchanged settings: Snakemake finds the
    files up to date and does nothing. Changed settings: every non-download step is re-run,
    because many PyPSA-USA scripts read the config directly, which Snakemake cannot track.
    build=False only returns the path (for parallel workers, which must not run Snakemake at once).
    """
    workflow = Path(workflow).resolve()
    study = yaml.safe_load(STUDY_CONFIG.read_text())
    name = settings.get("run", {}).get("name", study["run"]["name"])   # notebook settings may set their own run
    sc = {**study.get("scenario", {}), **settings.get("scenario", {})}   # notebook wins, as in Snakemake
    target = (Path("resources") / name / "networks" / sc["interconnect"][0]
              / f"elec_s{sc['simpl'][0]}_c{sc['clusters'][0]}_ec_l{ll}_{opts}.nc")
    if not build:
        return workflow / target
    NOTEBOOK_CONFIG.write_text(HEADER + yaml.safe_dump(settings, sort_keys=False))

    # settings the files in resources/ were last built with (missing = assume they match)
    stamp = workflow / "resources" / name / "built_with_settings.json"
    current = json.dumps({"config.ercot.yaml": study, "notebook": settings}, sort_keys=True)
    changed = stamp.exists() and stamp.read_text() != current

    snakemake = [str(Path(sys.executable).parent / "snakemake"), "--configfile", str(STUDY_CONFIG),
                 str(NOTEBOOK_CONFIG), "--scheduler", "greedy",
                 "--rerun-triggers", "mtime"]   # setting changes are tracked by the stamp above
    cmd = snakemake + ["--cores", str(cores), str(target)]
    if changed:
        graph = subprocess.run(snakemake + ["--rulegraph", str(target)], cwd=workflow,
                               capture_output=True, text=True, check=True).stdout
        rules = [l.split('label = "')[1].split('"')[0] for l in graph.splitlines() if 'label = "' in l]
        cmd += ["--forcerun", *[r for r in rules if not r.startswith("retrieve")]]
        print("PyPSA-USA settings changed: rebuilding the network (this can take a while) ...")
    log = workflow / "logs" / "notebook_build.log"
    log.parent.mkdir(exist_ok=True)
    with open(log, "w") as f:
        result = subprocess.run(cmd, cwd=workflow, stdout=f, stderr=subprocess.STDOUT)
    if result.returncode != 0:
        tail = "".join(log.read_text().splitlines(keepends=True)[-30:])
        raise RuntimeError(f"PyPSA-USA build failed. Last lines of {log}:\n{tail}")
    stamp.parent.mkdir(parents=True, exist_ok=True)
    stamp.write_text(current)
    print("Network:", target)
    return workflow / target


class PyPSAUSA:
    def __init__(self, workflow, network_path, scenario=None):
        self.workflow = Path(workflow).resolve()          # absolute: constraints() changes directory
        self.scenario = scenario                          # corrections.py scenario assumptions (None: PyPSA-USA's costs)
        self.path = Path(network_path).resolve()
        self.network_file = self.path.name
        self.config = pypsa.Network(self.path).meta              # PyPSA-USA config used to build this network
        self.opts = [o for o in self.config["wildcards"]["opts"].split("-") if o]
        prm = (scenario or {}).get("prm")
        if prm is not None:          # reserve margin: PyPSA-USA's own ERM constraint, Texas-wide ("all" buses)
            self.opts = [o for o in self.opts if o != "ERM"] + ["ERM"]
            self.config = copy.deepcopy(self.config)
            self.config["electricity"]["erm"] = {"all": float(prm)}
        sys.path.insert(0, str(self.workflow / "scripts"))
        import solve_network                                     # PyPSA-USA's own solve code
        self._solve = solve_network

    def raw_network(self):
        """The network file as PyPSA-USA built it (no solve-step preparation), plus corrections.py."""
        return corrections.apply(pypsa.Network(self.path), self.workflow, self.path, self.scenario)

    def load_network(self):
        """PyPSA-USA network plus corrections.py, prepared exactly as PyPSA-USA's solve step prepares it."""
        n = self.raw_network()
        np.random.seed(self.config["solving"]["options"].get("seed", 123))
        n = self._solve.prepare_network(n, self.config["solving"]["options"])
        n.config, n.opts = self.config, self.opts
        return n

    def constraints(self, n, snapshots):
        """PyPSA-USA's extra constraints (paired fwd/rev expansion, land use, and any policy opts)."""
        cwd = os.getcwd()
        os.chdir(self.workflow)                                  # PyPSA-USA reads its data with relative paths
        try:
            n.config, n.opts = self.config, self.opts
            self._solve.extra_functionality(n, snapshots)
        finally:
            os.chdir(cwd)

    def costs_table(self):
        """New-build costs in this network (from PyPSA-USA / NREL ATB): one row per technology."""
        n = self.raw_network()
        new = pd.concat([n.generators.query("build_year == @n.investment_periods[0] and p_nom == 0 and p_nom_extendable"),
                         n.storage_units.query("p_nom_extendable and p_nom == 0")])
        return (new.groupby("carrier")[["capital_cost", "marginal_cost"]].mean().round(1)
                   .rename(columns={"capital_cost": "capital cost ($/MW-yr)",
                                    "marginal_cost": "marginal cost ($/MWh)"}))
