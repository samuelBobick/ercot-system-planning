"""Least-cost and MGA solves on PyPSA-USA's network, result summaries, and the result cache.

Usage:
    study = Study(PyPSAUSA(workflow, build_network(workflow, settings, ll, opts)), solver, results_dir)
    lc = study.run()                        # least cost
    study.run("tx", "max", 0.05)            # MGA: max new transmission within 5% of least cost
"""
import hashlib
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from linopy import LinearExpression

import corrections

SUMMARY_VERSION = "active-assets-v1+sunk-tx-v1+zone-builds-v1+lines-v1"   # part of the result-cache key: bump when summarize() changes

# Technology groups for summaries and charts (fixed order). Labels only; the model keeps PyPSA-USA carriers.
GROUP = {"onwind": "wind", "offwind_floating": "wind", "CCGT": "CCGT",
         **{f"{h}hr_battery_storage": "battery" for h in (2, 4, 6, 8, 10)}, "battery": "battery", "solar": "solar", "nuclear": "nuclear",
         "EGS": "geothermal", "geothermal": "geothermal", "OCGT": "OCGT", "coal": "coal"}
GROUPS = ["wind", "CCGT", "battery", "solar", "nuclear", "geothermal", "OCGT", "coal", "other"]


def group(carrier):
    return GROUP.get(carrier, "other")


def new_candidates(n):
    """Extendable assets with no existing capacity: PyPSA-USA's new-build candidates."""
    g, s = n.generators, n.storage_units
    return g.index[g.p_nom_extendable & (g.p_nom == 0)], s.index[s.p_nom_extendable & (s.p_nom == 0)]


def corridors(n):
    """Transmission corridors between model nodes: PyPSA-USA _fwd/_rev link pairs (ReEDS zones), and AC lines
    (TAMU network, one per node pair; see corrections.rebuild_tamu_lines)."""
    fwd = n.links.index[n.links.index.astype(str).str.endswith("_fwd")]
    return pd.Index(list(fwd.astype(str).str.removesuffix("_fwd")) + list(n.lines.index), name="corridor")


def corridor_table(n, attr="nom"):
    """Per corridor: bus0, bus1, length and usable transfer capacity `mw` (MW; link p_<attr>, or line
    s_<attr> x s_max_pu), plus `per_mw`, the model's capacity variable per usable MW. attr: 'nom' or 'nom_opt'."""
    l = n.links.loc[n.links.index.astype(str).str.endswith("_fwd")]
    links = pd.DataFrame({"bus0": l.bus0.values, "bus1": l.bus1.values, "length": l.length.values,
                          "mw": l[f"p_{attr}"].values, "per_mw": 1.0, "component": "Link", "element": l.index},
                         index=l.index.astype(str).str.removesuffix("_fwd"))
    ln = n.lines
    lines = pd.DataFrame({"bus0": ln.bus0, "bus1": ln.bus1, "length": ln.length, "mw": ln[f"s_{attr}"] * ln.s_max_pu,
                          "per_mw": 1 / ln.s_max_pu, "component": "Line", "element": ln.index})
    return pd.concat([links, lines]).rename_axis("corridor")


def co2_intensity(n):
    """t CO2 per MWh_e, per generator (carrier emissions per MWh fuel / efficiency)."""
    return n.generators.carrier.map(n.carriers.co2_emissions).fillna(0) / n.generators.efficiency


def summarize(n):
    """Cost, capacity, transmission and CO2 of a solved network.

    Capacity is split by what happens to today's plants in the model year: retired by age (build year +
    lifetime falls before it, so PyPSA doesn't dispatch them), retired economically (in service, but the
    model chose not to keep them), or kept. Only plants in service in the model year count as kept or new.
    """
    g, s = n.generators, n.storage_units

    def by_group(df, col):
        return (df[col].groupby(df.carrier.map(group)).sum() / 1e3).reindex(GROUPS, fill_value=0)

    period = n.investment_periods[-1] if len(n.investment_periods) else None
    gs = pd.concat([g[["carrier", "bus", "p_nom", "p_nom_opt"]], s[["carrier", "bus", "p_nom", "p_nom_opt"]]])
    gs["active"] = pd.concat([n.components[c].get_active_assets(period) for c in ("Generator", "StorageUnit")])
    gs["new"] = (gs.p_nom_opt - gs.p_nom).clip(lower=0).where(gs.active, 0)
    gs["kept"] = gs[["p_nom_opt", "p_nom"]].min(axis=1).where(gs.active, 0)
    gs["retired_age"] = gs.p_nom.where(~gs.active, 0)
    gs["retired_economic"] = (gs.p_nom - gs.p_nom_opt).clip(lower=0).where(gs.active, 0)
    k = corridor_table(n)
    tx = (corridor_table(n, "nom_opt").mw - k.mw).clip(lower=0) / 1e3
    w = n.snapshot_weightings.generators
    cost = n.statistics.capex().sum() + n.statistics.opex().sum()
    return dict(
        cost=(float(np.sum(cost)) - corrections.sunk_cost(n)) / 1e9,     # $bn/yr, excl. sunk transmission
        new=by_group(gs, "new"),                                          # GW new, by group
        kept=by_group(gs, "kept"),                                        # GW existing kept (in service)
        existing=by_group(gs, "p_nom"),                                   # GW existing today
        retired_age=by_group(gs, "retired_age"),                          # GW past build year + lifetime
        retired_economic=by_group(gs, "retired_economic"),                # GW in service but not kept
        new_by_carrier=gs.groupby("carrier").new.sum() / 1e3,             # GW new, by PyPSA-USA carrier
        new_by_zone=(gs.pivot_table(index="bus", columns=gs.carrier.map(group), values="new", aggfunc="sum")
                     .reindex(columns=GROUPS, fill_value=0).fillna(0) / 1e3),   # GW new, zone x group
        tx=tx,                                                            # GW new per corridor (usable)
        tx_twkm=float((tx * k.length).sum() / 1e3),                       # TW-km new
        co2=float((n.generators_t.p.mul(w, axis=0) * co2_intensity(n)).sum().sum() / 1e6),  # Mt/yr
    )


def weights_for(n, target):
    """MGA objective weights. target: 'tech:<carrier>' or 'tech:battery' (new capacity),
    'tx' (total new MW-km), 'corridor:<name>' (new MW on one corridor), or 'co2'."""
    kind, _, name = target.partition(":")
    new_g, new_s = new_candidates(n)
    if kind == "tech" and name == "battery":
        return {"StorageUnit": {"p_nom": {i: 1 for i in new_s}}}
    if kind == "tech":
        return {"Generator": {"p_nom": {i: 1 for i in new_g if n.generators.at[i, "carrier"] == name}}}
    if kind in ("tx", "corridor"):   # fwd links only: PyPSA-USA's constraint makes rev expand by the same amount
        t = corridor_table(n)
        t = t if kind == "tx" else t.loc[[name]]
        w = (t.length if kind == "tx" else 1.0) / t.per_mw        # per unit of usable MW(-km)
        attr = {"Link": "p_nom", "Line": "s_nom"}
        return {c: {attr[c]: dict(zip(t.element[t.component == c], w[t.component == c]))}
                for c in t.component.unique()}
    if kind == "co2":
        w = n.snapshot_weightings.generators
        return {"Generator": {"p": pd.DataFrame(np.outer(w, co2_intensity(n)), index=n.snapshots,
                                                columns=n.generators.index)}}
    raise ValueError(target)


class Study:
    """Least-cost and MGA runs on one PyPSA-USA network, cached in memory and in `results_dir`."""

    def __init__(self, usa, solver, results_dir):
        self.usa, self.solver = usa, solver
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.net = usa.raw_network()                    # unsolved network, for maps and candidate lists
        # cache resets if the network is rebuilt, corrections.py changes, or the summary groups or format change
        # ... or the solver or its options, or the scenario (corrections.py assumptions), change
        groups = hashlib.md5(repr((sorted(GROUP.items()), GROUPS)).encode()).hexdigest()[:8]
        solver_id = hashlib.md5(repr(sorted(solver.items())).encode()).hexdigest()[:8]
        scenario = {**corrections.NO_SCENARIO, **(usa.scenario or {})}
        scenario_id = hashlib.md5(repr(sorted(scenario.items())).encode()).hexdigest()[:8]
        self._stamp = (f"{usa.network_file}-{usa.path.stat().st_mtime_ns}-{corrections.VERSION}-{groups}"
                       f"-{SUMMARY_VERSION}-{solver_id}-{scenario_id}")
        self._base, self._mem = {}, {}

    def base(self, expansion=True):
        """Solved least-cost network (with or without transmission expansion)."""
        if expansion not in self._base:
            n = self.usa.load_network()
            if not expansion:
                n.links["p_nom_extendable"] = False      # freeze today's transfer limits
                n.lines["s_nom_extendable"] = False
            status, cond = n.optimize(multi_investment_periods=True, extra_functionality=self.usa.constraints,
                                      **self.solver)
            assert status == "ok", (status, cond)
            n.model.solver_model = None                  # allows copying the solved network
            # total system cost = objective + costs outside the model (non-extendable assets), minus the sunk
            # construction cost of existing transmission (see corrections.price_transmission); kept for the MGA budget
            n.total_cost = float(np.sum(n.statistics.capex().sum() + n.statistics.opex().sum())) - corrections.sunk_cost(n)
            n.fixed_cost = n.total_cost - n.objective
            self._base[expansion] = n
        return self._base[expansion]

    def mga(self, n, terms, slack, total_cost, fixed_cost):
        """PyPSA's optimize_mga steps, plus PyPSA-USA's constraints, with each cost counted once in the budget.
        terms: [(coefficient, weights), ...]; the objective sum(coefficient * weights) is minimized."""
        m = n.optimize.create_model(multi_investment_periods=True)
        self.usa.constraints(n, n.snapshots)
        obj = m.objective if isinstance(m.objective, LinearExpression) else m.objective.expression
        m.add_constraints(obj + fixed_cost <= (1 + slack) * total_cost, name="budget")
        m.objective = sum(c * n.optimize.build_linexpr_from_weights(w, model=m) for c, w in terms)
        status, cond = n.optimize.solve_model(**self.solver)
        assert status == "ok", (status, cond)
        return n

    def run(self, target=None, sense="min", slack=None, expansion=True):
        """Least cost if target is None; otherwise MGA on `target` within `slack` of least cost. Cached."""
        key = (self._stamp, target, sense, slack, expansion)
        if key in self._mem:
            return self._mem[key]
        f = self.results_dir / (hashlib.md5(repr(key).encode()).hexdigest() + ".pkl")
        if f.exists():
            self._mem[key] = pickle.loads(f.read_bytes())
            return self._mem[key]
        n = b = self.base(expansion)
        if target is not None:
            # copy(snapshots=...) avoids a PyPSA 1.3 copy bug that drops the time index of empty tables
            n = self.mga(b.copy(snapshots=b.snapshots), [(1 if sense == "min" else -1, weights_for(b, target))],
                         slack, b.total_cost, b.fixed_cost)
        self._mem[key] = summarize(n)
        f.write_bytes(pickle.dumps(self._mem[key]))
        return self._mem[key]

    def run_direction(self, targets, direction, scale, slack):
        """MGA in a direction of a near-optimal space (as PyPSA's optimize_mga_in_direction, with this budget).

        targets:   {axis: target}, targets as in weights_for ('tech:EGS', 'tech:battery', 'tx', ...)
        direction: {axis: component of a unit vector}; the run maximizes sum(direction * axis / scale)
        scale:     {axis: value in summary units (GW, or TW-km for 'tx')} that each axis is divided by
        """
        key = (self._stamp, "direction", tuple(targets.items()),
               tuple(round(float(direction[a]), 6) for a in targets),
               tuple(round(float(scale[a]), 6) for a in targets), slack)
        if key in self._mem:
            return self._mem[key]
        f = self.results_dir / (hashlib.md5(repr(key).encode()).hexdigest() + ".pkl")
        if f.exists():
            self._mem[key] = pickle.loads(f.read_bytes())
            return self._mem[key]
        b = self.base()
        # model units per summary unit: MW per GW, MW-km per TW-km
        unit = {a: 1e6 if t == "tx" else 1e3 for a, t in targets.items()}
        # an axis whose maximum is ~0 cannot move within the budget; any positive scale gives the same result
        s = {a: scale[a] if scale[a] > 1e-6 else 1.0 for a in targets}
        terms = [(-float(direction[a]) / (s[a] * unit[a]), weights_for(b, t)) for a, t in targets.items()]
        n = self.mga(b.copy(snapshots=b.snapshots), terms, slack, b.total_cost, b.fixed_cost)
        self._mem[key] = summarize(n)
        f.write_bytes(pickle.dumps(self._mem[key]))
        return self._mem[key]
