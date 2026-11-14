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

Transmission costs (all corridors)
----------------------------------
PyPSA-USA charges each corridor link its annualized *construction* cost on its whole capacity, so
today's grid pays to be rebuilt every year (~$1.9 bn/yr), while existing plants pay only fixed O&M. It
also has no O&M term for transmission. We treat lines the way plants are treated, and raise build costs:
  - capital cost: each corridor's ReEDS 500 kV cost (overnight, routed, 2023 USD, excluding substations;
    recovered from PyPSA-USA's capital_cost / annuity(60 yr, 4.4%)) times TX_CAPEX_MULTIPLIER (1.5).
    Corridors span $1,444-2,423/MW-km before scaling, $2,170-3,630 (median ~$3,320) after.
  - fixed O&M: TX_FOM (1.5%) of that capital cost per year, on all capacity, existing and new -- the
    value ReEDS uses for all transmission and the Danish Energy Agency's (PyPSA technology-data).
  - new capacity pays (annuity + O&M) x capital cost per MW-yr; existing capacity pays O&M only.
PyPSA charges one capital_cost on a link's whole p_nom_opt, so links are priced at (annuity + O&M) and
the construction part of the existing capacity -- annuity x capital cost x p_nom, a constant, since
existing capacity can't be removed -- is stored per link as `sunk_capital_cost` and subtracted from the
total system cost (and so from the MGA budget) in model.py. This is equivalent to splitting every
corridor into a sunk existing part and an expandable new part. Applies to our Panhandle corridors too.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pypsa

PANHANDLE = "p48"
GAS_PRICE_ZONE = "p63"                 # North / DFW: where p48's gas prices come from
GAS_CARRIERS = ["CCGT", "OCGT"]
TX_CAPEX_MULTIPLIER = 1.5              # on ReEDS corridor capital costs (high transmission-cost case)
TX_FOM = 0.015                         # transmission fixed O&M, fraction of capital cost per year (ReEDS, DEA)
TX_ANNUITY = (60, 0.044)               # PyPSA-USA's transmission recovery period and WACC (cluster_network.add_itls)
COST_FILE = "repo_data/ReEDS_Constraints/transmission/transmission_distance_cost_500kVac_ba.csv"
VERSION = "panhandle-corridors-v1+p48-gas-price-v1+tx-cost-1.5x-fom1.5-v1"     # part of the result-cache key: bump when this file changes results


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


def price_transmission(n):
    """Reprice corridor links (in place): new capacity pays construction + O&M, existing capacity O&M only.
    Returns a table of overnight capital cost per corridor."""
    from _helpers import calculate_annuity                             # PyPSA-USA's (on sys.path via PyPSAUSA)

    if "sunk_capital_cost" in n.links:                                  # already applied
        return pd.DataFrame()
    links = n.links.index[n.links.index.str.endswith(("_fwd", "_rev"))]
    annuity = calculate_annuity(*TX_ANNUITY)
    # PyPSA-USA: capital_cost = annuity * overnight $/MW / 2 per direction (the /2 splits it over fwd and rev)
    capex = n.links.loc[links, "capital_cost"] / annuity * TX_CAPEX_MULTIPLIER    # overnight $/MW, per direction
    n.links["sunk_capital_cost"] = 0.0
    n.links.loc[links, "capital_cost"] = (annuity + TX_FOM) * capex
    n.links.loc[links, "sunk_capital_cost"] = annuity * capex              # per MW of existing capacity
    fwd = links[links.str.endswith("_fwd")]
    return pd.DataFrame({"length (km)": n.links.loc[fwd, "length"],
                         "overnight ($/MW-km)": 2 * capex[fwd] / n.links.loc[fwd, "length"]})


def sunk_cost(n):
    """$/yr of construction cost on existing transmission that price_transmission() treats as sunk."""
    if "sunk_capital_cost" not in n.links:
        return 0.0
    return float((n.links.sunk_capital_cost.fillna(0) * n.links.p_nom).sum())


def apply(n, workflow, network_path):
    """All our corrections, in order."""
    add_panhandle_corridors(n, workflow, network_path)
    price_panhandle_gas(n)
    price_transmission(n)
    return n
