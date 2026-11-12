"""Our corrections to PyPSA-USA's network. Unlike pypsa_usa.py, everything here IS a modeling choice.

Panhandle corridors (p48 <-> ERCOT)
-----------------------------------
PyPSA-USA keeps ERCOT's Panhandle (CREZ) substations in the Texas network, but ReEDS files them
under zone p48 (SPP / Eastern Interconnect). With the ReEDS transport model, cluster_network.py
replaces every physical line with ReEDS inter-zone transfer limits, and ReEDS has no p48 <-> ERCOT
limit, so p48 ends up as an island (~4 GW of wind, ~30 MW of load). The `tamu` network and
county-level ReEDS limits don't fix it either (they also drop or near-zero these lines).

We add the missing corridors back as PyPSA-USA-style _fwd/_rev AC links:
  - route, length and build cost: ReEDS 500 kV AC distance/cost file, which PyPSA-USA already
    uses for expansion costs (transmission_distance_cost_500kVac_ba.csv)
  - existing capacity: sum of PyPSA-USA's own physical line ratings (s_nom) crossing the zone
    boundary in the pre-clustering network elec_s{simpl}.nc, times PyPSA-USA's lines.s_max_pu
    (0.7) -- the same s_nom <-> ReEDS-MW conversion PyPSA-USA uses when calibrating TAMU lines
    (calibrate_tamu_transmission_capacity)
  - cost/efficiency/lifetime formulas: copied from PyPSA-USA's add_itls (cluster_network.py)

Panhandle gas prices (p48 CCGT/OCGT)
------------------------------------
PyPSA-USA leaves every CCGT and OCGT in p48 -- existing units and new-build candidates -- with a
marginal cost of $0/MWh. Every other zone gets an EIA fuel price ($13-46/MWh). p48 is the one bus
tagged as SPP (reeds_ba SWPP, Eastern Interconnect), and the fuel price PyPSA-USA attaches to gas
plants is looked up by region, so p48's gas plants never get one. (The existing p48 plants do carry a
fuel_cost of $3.20/MMBtu, about p63's $3.19, but it is not turned into a marginal cost.) While p48 was
an island this did not matter. Once the corridors above connect it, the model builds ~37 GW of
"free-fuel" OCGT there, runs it at a ~90% capacity factor, and curtails West Texas wind to make room.

We price p48's gas like North / DFW (p63), the ERCOT zone it connects to with the larger corridor:
  - p63's cost per MWh of fuel burned, marginal_cost * efficiency, capacity-weighted over p63 units of
    the same carrier and vintage (existing / new-build candidate)
  - divided by each p48 unit's own efficiency, so p48's (slightly less efficient) units pay more per MWh_e
p63 rather than West (p60) because West's CCGT price ($5.4/MWh) is itself unusually low. Only gas
carriers with a $0 marginal cost in p48 and a positive one in p63 are changed; if PyPSA-USA fixes this
upstream, nothing is changed.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pypsa

PANHANDLE = "p48"
GAS_PRICE_ZONE = "p63"                 # North / DFW: where p48's gas prices come from
GAS_CARRIERS = ["CCGT", "OCGT"]
COST_FILE = "repo_data/ReEDS_Constraints/transmission/transmission_distance_cost_500kVac_ba.csv"
VERSION = "panhandle-corridors-v1+p48-gas-price-v1"     # part of the result-cache key: bump when this file changes results


def missing_panhandle_corridors(workflow, network_path, n):
    """One row per ERCOT zone the Panhandle has physical lines to but no PyPSA-USA link."""
    workflow, network_path = Path(workflow), Path(network_path)
    simpl = n.meta["wildcards"]["simpl"]
    s = pypsa.Network(network_path.parent / f"elec_s{simpl}.nc")          # pre-clustering network
    zone = s.buses.reeds_zone
    lines = s.lines.assign(z0=s.lines.bus0.map(zone), z1=s.lines.bus1.map(zone))
    cross = lines[(lines.z0 == PANHANDLE) ^ (lines.z1 == PANHANDLE)]
    other = cross.z0.where(cross.z1 == PANHANDLE, cross.z1)
    s_nom = cross.s_nom.groupby(other).sum()

    linked = set(n.links.bus0[n.links.bus1 == PANHANDLE]) | set(n.links.bus1[n.links.bus0 == PANHANDLE])
    s_nom = s_nom[s_nom.index.isin(n.buses.index) & ~s_nom.index.isin(linked)]

    costs = pd.read_csv(workflow / COST_FILE)
    costs = costs[costs.r == PANHANDLE].set_index("rr")
    return pd.DataFrame({
        "s_nom": s_nom,
        "p_nom": s_nom * n.meta["lines"]["s_max_pu"],
        "length_miles": costs.length_miles.reindex(s_nom.index),
        "USD2004perMW": costs.USD2004perMW.reindex(s_nom.index),
    }).rename_axis("zone")


def add_panhandle_corridors(n, workflow, network_path):
    """Add the missing p48 <-> ERCOT corridors to `n` (in place). Returns the table of what was added."""
    from _helpers import calculate_annuity                             # PyPSA-USA's (on sys.path via PyPSAUSA)

    if PANHANDLE not in n.buses.index:
        return pd.DataFrame()
    assert not n.global_constraints.type.str.contains("transmission").any(), \
        "A transmission volume/cost limit is set; these links would sit outside it."
    add = missing_panhandle_corridors(workflow, network_path, n)
    assert add.length_miles.notna().all(), f"No ReEDS cost entry for {list(add.index[add.length_miles.isna()])}"
    if add.empty:
        return add

    template = n.links[n.links.carrier == "AC"].iloc[0]                 # match PyPSA-USA's other AC links
    # formulas from PyPSA-USA cluster_network.add_itls
    usd2023 = add.USD2004perMW * (314.54 / 188.9)
    capital_cost = calculate_annuity(60, 0.044) * usd2023 / 2         # /2: cost split over fwd and rev
    efficiency = 1 - (add.length_miles / 100) * 0.01
    for direction, b0, b1 in [("fwd", PANHANDLE, None), ("rev", None, PANHANDLE)]:
        names = PANHANDLE + "||" + add.index + "_" + direction
        n.add("Link", names,
              bus0=add.index if b0 is None else b0, bus1=add.index if b1 is None else b1,
              carrier="AC", p_nom=add.p_nom.values, p_nom_min=add.p_nom.values,
              p_nom_max=template.p_nom_max, p_nom_extendable=template.p_nom_extendable,
              p_min_pu=0.0, p_max_pu=1.0, length=(add.length_miles * 1.6093).values,
              capital_cost=capital_cost.values, efficiency=efficiency.values,
              build_year=template.build_year, lifetime=template.lifetime)
    add["capital_cost"] = capital_cost
    return add


def price_panhandle_gas(n):
    """Give p48's $0 CCGT/OCGT units p63's fuel cost (in place). Returns a table of what was changed."""
    g = n.generators
    if PANHANDLE not in n.buses.index:
        return pd.DataFrame()
    dynamic = n.generators_t.marginal_cost.columns
    rows = []
    for carrier in GAS_CARRIERS:
        for existing in (True, False):
            sel = (g.carrier == carrier) & ((g.p_nom > 0) == existing)
            fix = g.index[sel & (g.bus == PANHANDLE) & (g.marginal_cost == 0)]
            ref = g.index[sel & (g.bus == GAS_PRICE_ZONE) & (g.marginal_cost > 0)]
            if fix.empty or ref.empty:
                continue
            assert not fix.union(ref).isin(dynamic).any(), "time-varying marginal costs: handle them here too"
            weights = g.loc[ref, "p_nom"] if existing else None
            fuel = np.average(g.loc[ref, "marginal_cost"] * g.loc[ref, "efficiency"], weights=weights)  # $/MWh_th
            n.generators.loc[fix, "marginal_cost"] = fuel / g.loc[fix, "efficiency"]
            rows += [{"generator": i, "carrier": carrier, "existing": existing, "p_nom": g.at[i, "p_nom"],
                      "efficiency": g.at[i, "efficiency"], "marginal_cost": n.generators.at[i, "marginal_cost"]}
                     for i in fix]
    return pd.DataFrame(rows)


def apply(n, workflow, network_path):
    """All our corrections, in order."""
    add_panhandle_corridors(n, workflow, network_path)
    price_panhandle_gas(n)
    return n
