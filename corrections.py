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
"""
from pathlib import Path

import pandas as pd
import pypsa

PANHANDLE = "p48"
COST_FILE = "repo_data/ReEDS_Constraints/transmission/transmission_distance_cost_500kVac_ba.csv"
VERSION = "panhandle-corridors-v1"     # part of the result-cache key: bump when this file changes results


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


def apply(n, workflow, network_path):
    """All our corrections, in order."""
    add_panhandle_corridors(n, workflow, network_path)
    return n
