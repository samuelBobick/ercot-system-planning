"""Our changes to PyPSA-USA's network. Unlike pypsa_usa.py, everything here IS a modeling choice.

Two kinds of change, applied by apply():
  - DATA FIXES, always on: places where PyPSA-USA's network is wrong or inconsistent with its own data
    (Panhandle corridors, gas running costs, sunk cost of existing transmission, existing-battery lifetime,
    EGS availability). Their settings are constants here.
  - SCENARIO ASSUMPTIONS, set per run in analysis.py's SCENARIO block and recorded in run_settings.yaml
    (transmission capital-cost multiplier and O&M, storage/geothermal tax credit). This file only holds
    the code that applies them; NO_SCENARIO is what you get without any (PyPSA-USA's own costs).

=============================== DATA FIXES ===============================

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

Lines of the TAMU (physical-line) network
-----------------------------------------
With model_topology.transmission_network: tamu, PyPSA-USA clusters its synthetic physical grid (elec_s{simpl}.nc)
into N nodes inside the ReEDS zones and keeps AC lines between them, then calibrates them to ReEDS
(calibrate_tamu_transmission_capacity in cluster_network.py). That calibration keys every clustered line by
the ReEDS zones of its two ends and deletes every line whose key isn't a ReEDS interface -- i.e. every line
between two nodes in the SAME zone, which is all the extra detail a finer network is for -- and gives each
remaining line crossing a zone boundary the WHOLE interface limit, however many lines cross it.
We rebuild the clustered lines from PyPSA-USA's own pre-clustering lines and busmap instead:
  - every physical line of elec_s{simpl}.nc whose ends are in different model nodes is kept, and lines are
    aggregated per node pair as PyPSA's clustering does (s_nom and b summed, x and r in parallel);
  - lines crossing a ReEDS interface (ReEDS's ITL file, the one PyPSA-USA calibrates with) are scaled together
    so their total s_nom is the ReEDS limit / s_max_pu -- PyPSA-USA's own s_nom <-> ReEDS-MW conversion --
    split in proportion to their physical ratings, with x and r scaled inversely (more conductors);
  - lines inside a zone, and across a boundary ReEDS has no limit for (the Panhandle, see above), keep their
    physical ratings;
  - length: haversine distance between the nodes x lines.length_factor, capital cost: PyPSA-USA's
    HVAC-overhead cost per MW-km (ATB, $1,541/MW-km overnight on s_nom; ~$2,200 per usable MW-km at s_max_pu
    0.7), as PyPSA-USA prices TAMU lines. Other columns (extendability, s_max_pu, build year, ...) are PyPSA-USA's.
Lines are named "<node>||<node>" like the ReEDS corridors. The sunk-cost and O&M treatment below applies to them
as to corridor links (per MW of s_nom). A ReEDS-topology network has no lines and is left as it is.

Gas and coal running costs (all zones: CCGT, OCGT, coal)
--------------------------------------------------------
PyPSA-USA's gas marginal costs don't follow from its own fuel prices. Every gas plant carries a fuel_cost
(EIA, ~$3.1-3.3/MMBtu in every zone), and fuel_cost * 3.412 / efficiency + vom_cost reproduces its CCGT
marginal cost in North, Central, South and Houston (p63-p67) to within $0.3/MWh. But:
  - p48 (Panhandle, the one bus tagged SPP) gets $0/MWh: its regional fuel-price lookup finds nothing.
    Once the Panhandle corridors connect it, the model builds ~37 GW of "free-fuel" OCGT there.
  - p60 (West) CCGT gets $5.4/MWh and p62 (Far West) $13.5/MWh, i.e. gas at ~$0.5 and ~$1.9/MMBtu,
    against their own fuel_cost of $3.19 and $3.14. The model then builds all its new CCGT in West.
  - OCGT costs are $19-46/MWh against $46-50/MWh from the same formula, in every zone.
We set every CCGT and OCGT, existing and new, to fuel_cost * 3.412 / efficiency + vom_cost (PyPSA-USA's
own fields; 3.412 MMBtu per MWh). New-build candidates carry no fuel_cost or vom_cost, so they take the
capacity-weighted values of the existing plants of the same carrier in their zone, or of all of Texas
where the zone has none. Result: CCGT ~$25-26/MWh and OCGT ~$46-50/MWh everywhere. Coal shows the same kind of
mismatch, ~$4-8/MWh below its own fuel_cost (e.g. North $23.4 vs $29.1), and gets the same formula
(coal ~$25-35/MWh).

Sunk cost of existing transmission (all corridors; TAMU lines too)
--------------------------------------------------
PyPSA-USA charges each corridor link its annualized *construction* cost on its whole capacity, so
today's grid pays to be rebuilt every year (~$1.9 bn/yr), while existing plants pay only fixed O&M.
PyPSA charges one capital_cost on a link's whole p_nom_opt, so we keep links priced per MW and store the
construction part of the existing capacity -- annuity x capital cost x p_nom, a constant, since existing
capacity can't be removed -- per link as `sunk_capital_cost`; model.py subtracts it from the total system
cost (and so from the MGA budget). Equivalent to splitting every corridor into a sunk existing part and
an expandable new part. Existing capacity then pays only the transmission O&M of the scenario (below).
Applies to our Panhandle corridors too.

Battery lifetime (existing fleet)
---------------------------------
New batteries already have a 20-year lifetime (ATB), but PyPSA-USA gives the existing batteries build
year 0 and an infinite lifetime, so today's fleet never ages out. We give existing batteries a
BATTERY_LIFETIME (20-year) life too. PyPSA-USA aggregates them into one unit per zone, so per-plant build
years are lost; we use the latest in-service year of any Texas battery in PyPSA-USA's plant data (built
2010-2026, proposed through 2028), i.e. the longest any of them could last. With 20 years every one of
them retires by 2048, so none is in service in the 2050 model year.

EGS availability (fresh-plant profile)
--------------------------------------
PyPSA-USA's EGS supply curve gives hourly capacity factors for 2030, 2040 and 2050, averaging 0.84, 0.79 and
0.27, with a deep summer dip by 2050. A 2050 build gets the 2050 profile, i.e. about a third of a new plant's
output -- most likely the output of a plant built earlier, after its reservoir has cooled. We give new EGS
the EGS_PROFILE_YEAR (2030) profile instead, the first year in the data, with its calendar moved to the model
year and averaged over each snapshot. Full mode (3-hour steps): this exact method reproduces PyPSA-USA's own
2050 profile to within 0.0005. Light mode (30 tsam segments) uses the same plain average per segment, which
differs from tsam's representation by up to 0.18 in a segment; light mode is a preview.

=========================== SCENARIO ASSUMPTIONS ===========================
(values come from analysis.py's SCENARIO; the numbers quoted are the ones chosen there)

Transmission costs (scenario keys tx_capex_multiplier, tx_fom)
--------------------------------------------------------------
  - capital cost: each corridor's ReEDS 500 kV cost (overnight, routed, 2023 USD, excluding substations;
    recovered from PyPSA-USA's capital_cost / annuity(60 yr, 4.4%)) times tx_capex_multiplier. Corridors
    span $1,444-2,423/MW-km at 1.0 (median $2,212); $2,170-3,630 (median ~$3,320) at 1.5.
  - fixed O&M: tx_fom of that capital cost per year, on all capacity, existing and new. 1.5%/yr is the
    value ReEDS uses for all transmission and the Danish Energy Agency's (PyPSA technology-data).
  - new capacity pays (annuity + O&M) x capital cost per MW-yr; existing capacity pays O&M only.

Existing plant lifetimes (scenario key lifetimes)
-------------------------------------------------
lifetimes = {technology: years} for the EXISTING fleet; a plant is retired in the model year if build year +
lifetime <= model year. Current values: NREL ATB 2024 technical life (wind, PV, CCGT, OCGT, coal 30; battery
15; nuclear 60; biomass 45; hydro 100) and ReEDS for gas/oil steam turbines (50). New builds keep PyPSA-USA's
lifetimes, which set how their capital cost is annualized.
  - CCGT, OCGT (incl. gas steam), coal, oil: PyPSA-USA merges each zone's plants into one unit with their
    capacity-weighted mean build year (and 55 / 70-year lives), so a zone's 1960s steam units and 2010s peakers
    age out together, at the mean. We split each merged unit by PyPSA-USA's plant data (EIA, existing and
    proposed plants, assigned to zones by location with data/zone_shapes.geojson, or to the nodes of a TAMU
    network with its clustered onshore regions) into the plants that are past
    their own lifetime by the model year -- build year + lifetime <= model year, or an EIA planned retirement
    before it -- and those that aren't. A plant's lifetime is lifetimes["gas_steam"] for "Natural Gas Steam
    Turbine", else lifetimes[its carrier]. Each part gets its plants' share of the unit's capacity and their
    capacity-weighted build year and lifetime; costs, efficiency and the rest are the unit's. A zone with no
    matching plants keeps its unit, with lifetimes[carrier].
  - onwind, solar, biomass, nuclear, hydro, battery: the existing units' lifetime is set (their build years are
    PyPSA-USA's, or 2028 for batteries, see the data fix above).
None leaves PyPSA-USA's lifetimes and merged units as they are.

Planning reserve margin (scenario key prm)
------------------------------------------
Not a change to the network: with prm set, pypsa_usa.PyPSAUSA adds PyPSA-USA's own ERM constraint
(scripts/opts/reserves.py, add_ERM_constraints) at solve time, for region "all" (every bus) with that margin.
In every snapshot each bus must balance (1 + prm) x its demand with generators at their availability
(p_max_pu x capacity), storage backed by its own reserve state of charge, and flows on the lines and links.
None leaves it off (PyPSA-USA's default for these runs).

Storage and geothermal investment tax credit (scenario keys itc_rate, itc_technologies)
-------------------------------------------------------------------------------------
The One Big Beautiful Bill Act (2025) kept the IRA's tech-neutral credits (sec. 45Y/48E) for energy
storage and geothermal, but phases them out for projects that begin construction after 2033 (75% in 2034,
50% in 2035, 0% from 2036). Wind and solar lose them for projects begun after July 4, 2026. Our single 2050
build year would get nothing under the law as written, so a credit here is a counterfactual policy case: e.g.
the 30% base sec. 48E ITC (prevailing-wage rules met, no bonus adders) kept indefinitely for new
batteries (every duration) and new EGS.
  - PyPSA-USA's own itc_modifier cuts a plant's whole capital_cost, which also holds its fixed O&M; the
    credit applies to investment only. So we leave itc_modifier at 0 and cut only the investment part:
    capital_cost -= (1 - ITC_MONETIZATION) * itc_rate * (capital_cost - fixed O&M per MW-yr),
    with PyPSA-USA's 10% monetization cost (apply_itc in add_extra_components.py).
  - fixed O&M: batteries, ATB opex_fixed_per_kw from PyPSA-USA's cost table (~20-22% of their capital_cost);
    EGS, the capacity-weighted fixed_om of PyPSA-USA's EGS supply curve (~$47/kW-yr, ~10%).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pypsa

PANHANDLE = "p48"
GAS_CARRIERS = ["CCGT", "OCGT"]
FUEL_CARRIERS = GAS_CARRIERS + ["coal"]   # running cost = fuel_cost * 3.412 / efficiency + vom_cost
MMBTU_PER_MWH = 3.412
TX_ANNUITY = (60, 0.044)               # PyPSA-USA's transmission recovery period and WACC (cluster_network.add_itls)
ITC_MONETIZATION = 0.10                # share of a credit lost to monetization (PyPSA-USA's apply_itc default)
NO_SCENARIO = dict(tx_capex_multiplier=1.0, tx_fom=0.0, itc_rate=0.0, itc_technologies=[],   # PyPSA-USA's own
                   lifetimes=None,                                                          # costs and plant ages,
                   prm=None)                                                                # no reserve margin
SPLIT_CARRIERS = ["CCGT", "OCGT", "coal", "oil"]     # merged units split by per-plant age
STEAM = "Natural Gas Steam Turbine"                  # EIA technology_description that gets lifetimes["gas_steam"]
ZONE_SHAPES = Path(__file__).resolve().parent / "data" / "zone_shapes.geojson"
BATTERY_LIFETIME = 20                  # years, existing batteries (new ones already have 20 in PyPSA-USA)
EGS_PROFILE_YEAR = 2030                # EGS supply-curve year whose profile new EGS gets (fresh reservoir)
COST_FILE = "repo_data/ReEDS_Constraints/transmission/transmission_distance_cost_500kVac_ba.csv"
ITL_FILE = "repo_data/ReEDS_Constraints/transmission/transmission_capacity_init_AC_ba_NARIS2024.csv"   # TAMU calibration
VERSION = "panhandle-corridors-v1+fuel-mc-from-fuel-cost-v2+lifetimes-v1+tx-sunk-v2+itc-investment-only-v2+battery-life20-v1+egs-profile2030-v1+tamu-lines-v1"     # part of the result-cache key: bump when this file changes results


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


def rebuild_tamu_lines(n, workflow, network_path):
    """TAMU network: replace PyPSA-USA's calibrated lines with its physical lines per node pair, scaled to the
    ReEDS limits across zone boundaries (in place). Returns one row per new line."""
    from _helpers import calculate_annuity                             # PyPSA-USA's (on sys.path via PyPSAUSA)

    if n.lines.empty or n.meta.get("_tamu_lines"):
        return pd.DataFrame()
    workflow, network_path = Path(workflow), Path(network_path)
    resources = network_path.parents[2]                                 # resources/<run>/networks/<interconnect>/
    w = n.meta["wildcards"]
    s = pypsa.Network(network_path.parent / f"elec_s{w['simpl']}.nc")             # pre-clustering network
    busmap = pd.read_csv(resources / "busmaps" / network_path.parent.name /
                         f"busmap_s{w['simpl']}_{w['clusters']}.csv", index_col=0).squeeze("columns").astype(str)
    busmap.index = busmap.index.astype(str)
    s_max_pu, length_factor = n.meta["lines"]["s_max_pu"], n.meta["lines"]["length_factor"]
    assert set(busmap) == set(n.buses.index), "busmap doesn't match the network's nodes"

    l = s.lines.copy()
    zone = s.buses.reeds_zone
    l["c0"], l["c1"] = l.bus0.map(busmap), l.bus1.map(busmap)
    l = l[l.c0 != l.c1]                                                  # lines inside one node disappear
    z0, z1 = l.bus0.map(zone), l.bus1.map(zone)
    l["interface"] = ["||".join(sorted(p)) if p[0] != p[1] else "" for p in zip(z0, z1)]
    itl = pd.read_csv(workflow / ITL_FILE)
    itl.columns = itl.columns.str.lower()
    itl["interface"] = ["||".join(sorted(p)) for p in zip(itl.r, itl.rr)]
    itl_s_nom = (np.maximum(itl.mw_f0, itl.mw_r0) / s_max_pu).groupby(itl.interface).max()
    physical = l.s_nom.groupby(l.interface).sum()
    calibrated = physical.index.isin(itl_s_nom.index) & (physical.index != "")
    factor = (itl_s_nom.reindex(physical.index) / physical).where(calibrated, 1.0)
    l["factor"] = l.interface.map(factor)
    in_network = itl.r.isin(zone.values) & itl.rr.isin(zone.values) & (np.maximum(itl.mw_f0, itl.mw_r0) > 0)
    missing = set(itl.interface[in_network]) - set(physical.index)
    assert not missing, f"ReEDS interfaces with no physical line in the network: {sorted(missing)}"

    l["s_nom"], l["b"], l["g"] = l.s_nom * l.factor, l.b * l.factor, l.g * l.factor
    l["x"], l["r"] = l.x / l.factor, l.r / l.factor
    pair = ["||".join(sorted(p)) for p in zip(l.c0, l.c1)]
    agg = l.groupby(pair).agg(s_nom=("s_nom", "sum"), b=("b", "sum"), g=("g", "sum"),
                              x=("x", lambda v: 1 / (1 / v).sum()), r=("r", lambda v: 1 / (1 / v).sum()),
                              physical_s_nom=("s_nom", lambda v: (v / l.loc[v.index, "factor"]).sum()),
                              n_lines=("s_nom", "size"))
    b0, b1 = agg.index.str.split("||", regex=False).str[0], agg.index.str.split("||", regex=False).str[1]
    xy = n.buses[["x", "y"]]
    agg["bus0"], agg["bus1"] = b0, b1
    agg["length"] = pypsa.geo.haversine_pts(xy.loc[b0].values, xy.loc[b1].values) * length_factor

    t = n.lines.iloc[0]                                                  # PyPSA-USA's other line attributes
    cost_per_km = (n.lines.capital_cost / n.lines.length).median()
    assert np.allclose(n.lines.capital_cost / n.lines.length, cost_per_km), "lines priced differently per km"
    keep = ["type", "carrier", "v_nom", "s_max_pu", "s_nom_extendable", "build_year", "lifetime",
            "terrain_factor", "num_parallel"]
    extension = t.s_nom_max - t.s_nom                                    # PyPSA-USA: s_nom + lines.max_extension
    assert np.allclose(n.lines.s_nom_max - n.lines.s_nom, extension) and (n.lines.s_nom_min == n.lines.s_nom).all()
    n.remove("Line", n.lines.index)
    n.add("Line", agg.index, bus0=agg.bus0.values, bus1=agg.bus1.values, s_nom=agg.s_nom.values,
          s_nom_min=agg.s_nom.values, s_nom_max=(agg.s_nom + extension).values,
          x=agg.x.values, r=agg.r.values, b=agg.b.values, g=agg.g.values, length=agg.length.values,
          capital_cost=(agg.length * cost_per_km).values, **{c: t[c] for c in keep if c in t.index})
    n.meta["_tamu_lines"] = True
    agg["overnight ($/MW-km)"] = cost_per_km / calculate_annuity(*TX_ANNUITY)
    return agg


def price_fuel(n):
    """Set every CCGT/OCGT/coal marginal cost to fuel_cost * 3.412 / efficiency + vom_cost (in place).
    Returns a table of old and new marginal costs."""
    g = n.generators
    dynamic = n.generators_t.marginal_cost.columns
    rows = []
    for carrier in FUEL_CARRIERS:
        units = g.index[g.carrier == carrier]
        assert not units.isin(dynamic).any(), "time-varying marginal costs: handle them here too"
        existing = units[(g.loc[units, "p_nom"] > 0) & g.loc[units, "fuel_cost"].notna()]
        w = g.loc[existing, "p_nom"]

        def weighted(col, idx):
            return float(np.average(g.loc[idx, col], weights=w[idx]))

        texas = {c: weighted(c, existing) for c in ("fuel_cost", "vom_cost")}
        by_zone = {b: {c: weighted(c, idx) for c in ("fuel_cost", "vom_cost")}
                   for b, idx in existing.groupby(g.loc[existing, "bus"]).items()}
        for i in units:
            ref = by_zone.get(g.at[i, "bus"], texas)
            fuel = g.at[i, "fuel_cost"] if pd.notna(g.at[i, "fuel_cost"]) else ref["fuel_cost"]
            vom = g.at[i, "vom_cost"] if pd.notna(g.at[i, "vom_cost"]) else ref["vom_cost"]
            new_mc = fuel * MMBTU_PER_MWH / g.at[i, "efficiency"] + vom
            rows.append({"generator": i, "carrier": carrier, "bus": g.at[i, "bus"], "existing": g.at[i, "p_nom"] > 0,
                         "before": g.at[i, "marginal_cost"], "after": new_mc})
            n.generators.at[i, "marginal_cost"] = new_mc
    return pd.DataFrame(rows).set_index("generator")


def price_transmission(n, capex_multiplier, fom):
    """Reprice corridor links and lines (in place): capital cost x capex_multiplier; new capacity pays
    construction + O&M (fom per year), existing capacity O&M only (its construction cost is sunk).
    Returns $/MW-km per corridor (links: per MW of p_nom; lines: per MW of s_nom)."""
    from _helpers import calculate_annuity                             # PyPSA-USA's (on sys.path via PyPSAUSA)

    if "sunk_capital_cost" in n.links or "sunk_capital_cost" in n.lines:    # already applied
        return pd.DataFrame()
    annuity = calculate_annuity(*TX_ANNUITY)
    lines = n.lines.index                                               # TAMU network (none with ReEDS zones)
    line_capex = n.lines.capital_cost / annuity * capex_multiplier      # overnight $/MW of s_nom
    n.lines["sunk_capital_cost"] = annuity * line_capex
    n.lines["capital_cost"] = (annuity + fom) * line_capex
    line_table = pd.DataFrame({"length (km)": n.lines.length, "overnight ($/MW-km)": line_capex / n.lines.length})
    links = n.links.index[n.links.index.astype(str).str.endswith(("_fwd", "_rev"))]
    # PyPSA-USA: capital_cost = annuity * overnight $/MW / 2 per direction (the /2 splits it over fwd and rev)
    capex = n.links.loc[links, "capital_cost"] / annuity * capex_multiplier    # overnight $/MW, per direction
    n.links["sunk_capital_cost"] = 0.0
    n.links.loc[links, "capital_cost"] = (annuity + fom) * capex
    n.links.loc[links, "sunk_capital_cost"] = annuity * capex              # per MW of existing capacity
    fwd = links[links.astype(str).str.endswith("_fwd")]
    link_table = pd.DataFrame({"length (km)": n.links.loc[fwd, "length"],
                               "overnight ($/MW-km)": 2 * capex[fwd] / n.links.loc[fwd, "length"]})
    link_table.index = fwd.astype(str).str.removesuffix("_fwd")
    return pd.concat([link_table, line_table.loc[lines]])


def sunk_cost(n):
    """$/yr of construction cost on existing transmission that price_transmission() treats as sunk."""
    total = 0.0
    if "sunk_capital_cost" in n.links:
        total += float((n.links.sunk_capital_cost.fillna(0) * n.links.p_nom).sum())
    if "sunk_capital_cost" in n.lines:
        total += float((n.lines.sunk_capital_cost.fillna(0) * n.lines.s_nom).sum())
    return total


def storage_geothermal_fom(n, workflow, carriers):
    """Fixed O&M ($/MW-yr) inside the capital_cost of new batteries (per carrier) and EGS (one value)."""
    import xarray as xr

    meta = n.meta
    run, year = meta["run"]["name"], int(n.investment_periods[0])
    atb = meta["costs"]["atb"]
    costs = pd.read_csv(workflow / "resources" / run / "costs" / f"costs_{year}.csv")
    costs = costs[(costs.atb_scenario == atb["scenario"]) & (costs.atb_model_case == atb["model_case"])
                  & (costs.parameter == "opex_fixed_per_kw")].set_index("pypsa-name").value
    fom = {c: 1e3 * float(costs[c]) for c in carriers if c in costs.index}
    interconnect, simpl = meta["wildcards"]["interconnect"], meta["wildcards"]["simpl"]
    specs = xr.open_dataset(workflow / "resources" / run / "profiles" / interconnect / f"specs_EGS_s{simpl}.nc")
    specs = specs.to_dataframe().dropna()
    fom["EGS"] = 1e3 * float(np.average(specs.fixed_om, weights=specs.avail_capacity_mw))
    return fom


def apply_storage_geothermal_itc(n, workflow, rate, technologies):
    """Cut the investment part of new `technologies`' capital_cost (batteries, EGS) by an ITC of `rate` (in place)."""
    if n.meta.get("_itc_applied") or not rate or not technologies:
        return pd.DataFrame()
    supported = set(n.storage_units.carrier[n.storage_units.carrier.str.contains("battery")]) | {"EGS"}
    assert set(technologies) <= supported, f"ITC is implemented for batteries and EGS only, not {set(technologies) - supported}"
    pypsa_usa_itc = n.meta["costs"].get("itc_modifier", {})
    assert not any(pypsa_usa_itc.get(c, 0) for c in technologies), \
        "PyPSA-USA's itc_modifier is also set for these carriers: the credit would count twice"
    fom = storage_geothermal_fom(n, workflow, technologies)
    cut = (1 - ITC_MONETIZATION) * rate
    rows = []
    for df in (n.storage_units, n.generators):
        new = df.index[df.carrier.isin(technologies) & df.p_nom_extendable & (df.p_nom == 0)]
        before = df.loc[new, "capital_cost"]
        investment = before - df.loc[new, "carrier"].map(fom)
        assert (investment > 0).all(), "fixed O&M larger than capital cost"
        df.loc[new, "capital_cost"] = before - cut * investment
        rows.append(pd.DataFrame({"carrier": df.loc[new, "carrier"], "before": before,
                                  "after": df.loc[new, "capital_cost"]}))
    n.meta["_itc_applied"] = True
    return pd.concat(rows)


def node_shapes(n, network_path):
    """Shapes of the model's nodes ("name" = bus): the ReEDS zones, or a TAMU network's clustered onshore regions."""
    if set(n.buses.index) <= {"p48", "p60", "p61", "p62", "p63", "p64", "p65", "p67"}:
        return ZONE_SHAPES
    network_path = Path(network_path)
    w = n.meta["wildcards"]
    return (network_path.parents[2] / "geospatial" / network_path.parent.name /
            f"regions_onshore_s{w['simpl']}_{w['clusters']}.geojson")


def plant_ages(workflow, carriers, shapes=ZONE_SHAPES):
    """Existing and proposed plants of `carriers` from PyPSA-USA's plant data, with model zone (the shape in
    `shapes` they're in), build year and planned retirement year."""
    import geopandas as gpd

    p = pd.read_csv(workflow / "resources" / "powerplants" / "powerplants.csv", low_memory=False)
    p = p[p.carrier.isin(carriers) & p.operational_status.isin(["existing", "proposed"])]
    zones = gpd.read_file(shapes)
    zones = (zones.set_crs(4326, allow_override=True) if Path(shapes) == ZONE_SHAPES else zones.to_crs(4326))
    zones = zones[["name", "geometry"]]
    pts = gpd.GeoDataFrame(p, geometry=gpd.points_from_xy(p.longitude, p.latitude), crs=4326)
    p = pd.DataFrame(gpd.sjoin(pts, zones, how="inner", predicate="within")).rename(columns={"name": "zone"})
    planned = pd.to_datetime(p.current_planned_generator_operating_date, errors="coerce").dt.year
    p["build"] = p.build_year.fillna(planned)
    p["retire"] = pd.to_datetime(p.planned_generator_retirement_date, errors="coerce").dt.year
    return p[["zone", "carrier", "technology_description", "p_nom", "build", "retire"]].dropna(subset=["build"])


def apply_lifetimes(n, workflow, lifetimes, shapes=ZONE_SHAPES):
    """Existing-fleet lifetimes (in place): split merged fossil units by per-plant age, set the rest."""
    if not lifetimes or n.meta.get("_lifetimes") == lifetimes:
        return pd.DataFrame()
    year = int(n.investment_periods[-1])
    carriers = [c for c in SPLIT_CARRIERS if c in lifetimes]
    plants = plant_ages(workflow, carriers, shapes)
    plants["life"] = plants.carrier.map(lifetimes).where(plants.technology_description != STEAM,
                                                          lifetimes.get("gas_steam", lifetimes.get("OCGT")))
    plants["end"] = plants.build + plants.life
    plants["retires"] = (plants.end <= year) | (plants.retire <= year)
    g = n.generators
    rows = []
    for i in g.index[g.carrier.isin(carriers) & (g.p_nom > 0)]:
        zone, carrier = g.at[i, "bus"], g.at[i, "carrier"]
        z = plants[(plants.zone == zone) & (plants.carrier == carrier)]
        if z.empty:
            n.generators.at[i, "lifetime"] = lifetimes[carrier]
            rows.append({"unit": i, "part": "unsplit", "GW": g.at[i, "p_nom"] / 1e3, "build_year": g.at[i, "build_year"],
                         "lifetime": lifetimes[carrier]})
            continue
        parts = {k: d for k, d in z.groupby("retires")}
        share_old = parts[True].p_nom.sum() / z.p_nom.sum() if True in parts else 0.0
        total = {c: g.at[i, c] for c in ("p_nom", "p_nom_max", "p_nom_min")}

        def vintage(d):   # capacity-weighted build year, and lifetime so that build + lifetime = weighted end year
            build = int(round(np.average(d.build, weights=d.p_nom)))
            return build, float(np.average(d.end, weights=d.p_nom)) - build

        if share_old > 0:
            old = f"{i} past lifetime"
            row = n.generators.loc[i].copy()
            for c, v in total.items():
                row[c] = v * share_old if np.isfinite(v) else v
            row["build_year"], row["lifetime"] = vintage(parts[True])
            if row["build_year"] + row["lifetime"] > year:   # retired by an EIA planned date, not by age
                row["lifetime"] = year - row["build_year"]
            n.generators.loc[old] = row
            for attr, df in n.generators_t.items():
                if i in df.columns:
                    df[old] = df[i]
            rows.append({"unit": i, "part": "past lifetime", "GW": row["p_nom"] / 1e3, "build_year": row["build_year"],
                         "lifetime": row["lifetime"]})
        if share_old < 1:
            for c, v in total.items():
                n.generators.at[i, c] = v * (1 - share_old) if np.isfinite(v) else v
            build, life = vintage(parts[False])
            n.generators.at[i, "build_year"], n.generators.at[i, "lifetime"] = build, life
            rows.append({"unit": i, "part": "in service", "GW": n.generators.at[i, "p_nom"] / 1e3, "build_year": build,
                         "lifetime": life})
        else:
            n.generators.drop(i, inplace=True)
            for attr, df in n.generators_t.items():
                df.drop(columns=[i], errors="ignore", inplace=True)
    # existing units of the other technologies: just their lifetime
    for c in ("onwind", "solar", "biomass", "nuclear", "hydro"):
        if c in lifetimes:
            idx = n.generators.index[(n.generators.carrier == c) & (n.generators.p_nom > 0)]
            n.generators.loc[idx, "lifetime"] = lifetimes[c]
    if "battery" in lifetimes:
        s_ = n.storage_units
        idx = s_.index[s_.carrier.str.contains("battery") & (s_.p_nom > 0)]
        n.storage_units.loc[idx, "lifetime"] = lifetimes["battery"]
    n.meta["_lifetimes"] = dict(lifetimes)
    return pd.DataFrame(rows)


def age_existing_batteries(n, workflow):
    """Give existing batteries BATTERY_LIFETIME and the latest Texas battery in-service year (in place)."""
    s = n.storage_units
    existing = s.index[s.carrier.str.contains("battery") & (s.p_nom > 0)]
    if existing.empty or (s.loc[existing, "lifetime"] == BATTERY_LIFETIME).all():
        return pd.DataFrame()
    plants = pd.read_csv(workflow / "resources" / "powerplants" / "powerplants.csv", low_memory=False)
    states = set(n.buses.reeds_state.dropna())
    b = plants[(plants.carrier == "battery") & plants.state.isin(states)]
    planned = pd.to_datetime(b.current_planned_generator_operating_date, errors="coerce").dt.year
    latest = int(b.build_year.fillna(planned).max())
    n.storage_units.loc[existing, "build_year"] = latest
    n.storage_units.loc[existing, "lifetime"] = BATTERY_LIFETIME
    return pd.DataFrame({"p_nom": s.loc[existing, "p_nom"], "build_year": latest, "lifetime": BATTERY_LIFETIME})


def egs_profile(n, workflow, year):
    """p_max_pu of every EGS generator from PyPSA-USA's EGS profile for `year`: calendar moved to the model
    year, averaged over each snapshot's duration."""
    import re
    import xarray as xr

    meta = n.meta
    run, interconnect, simpl = meta["run"]["name"], meta["wildcards"]["interconnect"], meta["wildcards"]["simpl"]
    prof = xr.open_dataset(workflow / "resources" / run / "profiles" / interconnect
                           / f"profile_EGS_s{simpl}.nc").capacity_factor
    egs = n.generators.index[n.generators.carrier == "EGS"]
    sn = n.snapshots.get_level_values(-1)
    hours = n.snapshot_weightings.generators.values.astype(int)
    out = {}
    for i in egs:
        sub, quality = i.split(" EGS")[0], int(re.search(r"Q(\d+)", i).group(1))
        x = prof.sel(sub_id=sub, Quality=quality, year=float(year)).to_series()
        x = x[x.index.year == year]
        x.index = x.index.map(lambda t: t.replace(year=sn[0].year))
        cum = np.concatenate([[0.0], np.cumsum(x.values)])
        pos = x.index.get_indexer(sn)
        assert (pos >= 0).all(), "snapshots outside the EGS profile"
        out[i] = (cum[pos + hours] - cum[pos]) / hours
    return pd.DataFrame(out, index=n.snapshots)


def fresh_egs_profile(n, workflow):
    """Give new EGS the EGS_PROFILE_YEAR profile (in place). Returns mean p_max_pu before and after."""
    egs = n.generators.index[n.generators.carrier == "EGS"]
    if egs.empty or n.meta.get("_egs_profile_year") == EGS_PROFILE_YEAR:
        return pd.DataFrame()
    before = n.generators_t.p_max_pu[egs].mean()
    new = egs_profile(n, workflow, EGS_PROFILE_YEAR)
    n.generators_t.p_max_pu.loc[:, egs] = new.values
    n.meta["_egs_profile_year"] = EGS_PROFILE_YEAR
    return pd.DataFrame({"before": before, "after": new.mean()})


def apply(n, workflow, network_path, scenario=None):
    """All our data fixes, plus the scenario's assumptions (analysis.py SCENARIO; None = NO_SCENARIO)."""
    sc = {**NO_SCENARIO, **(scenario or {})}
    assert set(sc) == set(NO_SCENARIO), f"unknown scenario keys: {set(sc) - set(NO_SCENARIO)}"
    workflow = Path(workflow)
    rebuild_tamu_lines(n, workflow, network_path)
    add_panhandle_corridors(n, workflow, network_path)
    price_fuel(n)
    price_transmission(n, sc["tx_capex_multiplier"], sc["tx_fom"])
    apply_storage_geothermal_itc(n, workflow, sc["itc_rate"], sc["itc_technologies"])
    age_existing_batteries(n, workflow)
    apply_lifetimes(n, workflow, sc["lifetimes"], node_shapes(n, network_path))
    fresh_egs_profile(n, workflow)
    return n


def data_fix_settings():
    """The data fixes' settings, for run_settings.yaml."""
    return {"battery_lifetime": BATTERY_LIFETIME, "egs_profile_year": EGS_PROFILE_YEAR,
            "fuel_carriers_repriced": FUEL_CARRIERS, "itc_monetization": ITC_MONETIZATION,
            "transmission_annuity": {"years": TX_ANNUITY[0], "wacc": TX_ANNUITY[1]}}
