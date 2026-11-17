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

Gas running costs (all zones, CCGT and OCGT)
--------------------------------------------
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
where the zone has none. Result: CCGT ~$25-26/MWh and OCGT ~$46-50/MWh everywhere. (Coal shows a smaller
mismatch, ~$4-8/MWh below its own fuel_cost; it is left as PyPSA-USA has it.)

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

Storage and geothermal investment tax credit (post-OBBBA, kept indefinitely)
---------------------------------------------------------------------------
The One Big Beautiful Bill Act (2025) kept the IRA's tech-neutral credits (sec. 45Y/48E) for energy
storage and geothermal, but phases them out for projects that begin construction after 2033 (75% in 2034,
50% in 2035, 0% from 2036). Wind and solar lose them for projects begun after July 4, 2026. Our single 2050
build year would get nothing under the law as written, so this is a counterfactual policy case: the 30%
base sec. 48E ITC (prevailing-wage rules met, no bonus adders) kept indefinitely for new batteries (every
duration) and new EGS.
  - PyPSA-USA's own itc_modifier cuts a plant's whole capital_cost, which also holds its fixed O&M; the
    credit applies to investment only. So we leave itc_modifier at 0 and cut only the investment part:
    capital_cost -= (1 - ITC_MONETIZATION) * ITC_RATE * (capital_cost - fixed O&M per MW-yr),
    with PyPSA-USA's 10% monetization cost (apply_itc in add_extra_components.py).
  - fixed O&M: batteries, ATB opex_fixed_per_kw from PyPSA-USA's cost table (~20-22% of their capital_cost);
    EGS, the capacity-weighted fixed_om of PyPSA-USA's EGS supply curve (~$47/kW-yr, ~10%).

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
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pypsa

PANHANDLE = "p48"
GAS_CARRIERS = ["CCGT", "OCGT"]
MMBTU_PER_MWH = 3.412
TX_CAPEX_MULTIPLIER = 1.5              # on ReEDS corridor capital costs (high transmission-cost case)
TX_FOM = 0.015                         # transmission fixed O&M, fraction of capital cost per year (ReEDS, DEA)
TX_ANNUITY = (60, 0.044)               # PyPSA-USA's transmission recovery period and WACC (cluster_network.add_itls)
ITC_RATE = 0.30                        # sec. 48E base investment tax credit, kept past its OBBBA phase-out
ITC_MONETIZATION = 0.10                # share of the credit lost to monetization (PyPSA-USA's apply_itc default)
ITC_STORAGE = [f"{h}hr_battery_storage" for h in (2, 4, 6, 8, 10)]
ITC_GENERATORS = ["EGS"]
BATTERY_LIFETIME = 20                  # years, existing batteries (new ones already have 20 in PyPSA-USA)
EGS_PROFILE_YEAR = 2030                # EGS supply-curve year whose profile new EGS gets (fresh reservoir)
COST_FILE = "repo_data/ReEDS_Constraints/transmission/transmission_distance_cost_500kVac_ba.csv"
VERSION = "panhandle-corridors-v1+gas-mc-from-fuel-cost-v1+tx-cost-1.5x-fom1.5-v1+itc30-storage-egs-v1+battery-life20-v1+egs-profile2030-v1"     # part of the result-cache key: bump when this file changes results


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


def price_gas(n):
    """Set every CCGT/OCGT marginal cost to fuel_cost * 3.412 / efficiency + vom_cost (in place).
    Returns a table of old and new marginal costs."""
    g = n.generators
    dynamic = n.generators_t.marginal_cost.columns
    rows = []
    for carrier in GAS_CARRIERS:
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


def storage_geothermal_fom(n, workflow):
    """Fixed O&M ($/MW-yr) inside the capital_cost of new batteries (per carrier) and EGS (one value)."""
    import xarray as xr

    meta = n.meta
    run, year = meta["run"]["name"], int(n.investment_periods[0])
    atb = meta["costs"]["atb"]
    costs = pd.read_csv(workflow / "resources" / run / "costs" / f"costs_{year}.csv")
    costs = costs[(costs.atb_scenario == atb["scenario"]) & (costs.atb_model_case == atb["model_case"])
                  & (costs.parameter == "opex_fixed_per_kw")].set_index("pypsa-name").value
    fom = {c: 1e3 * float(costs[c]) for c in ITC_STORAGE}
    interconnect, simpl = meta["wildcards"]["interconnect"], meta["wildcards"]["simpl"]
    specs = xr.open_dataset(workflow / "resources" / run / "profiles" / interconnect / f"specs_EGS_s{simpl}.nc")
    specs = specs.to_dataframe().dropna()
    fom["EGS"] = 1e3 * float(np.average(specs.fixed_om, weights=specs.avail_capacity_mw))
    return fom


def apply_storage_geothermal_itc(n, workflow):
    """Cut the investment part of new batteries' and EGS's capital_cost by the ITC (in place)."""
    if n.meta.get("_itc_applied"):
        return pd.DataFrame()
    pypsa_usa_itc = n.meta["costs"].get("itc_modifier", {})
    assert not any(pypsa_usa_itc.get(c, 0) for c in ITC_STORAGE + ITC_GENERATORS), \
        "PyPSA-USA's itc_modifier is also set for these carriers: the credit would count twice"
    fom = storage_geothermal_fom(n, workflow)
    cut = (1 - ITC_MONETIZATION) * ITC_RATE
    rows = []
    for c, carriers in (("StorageUnit", ITC_STORAGE), ("Generator", ITC_GENERATORS)):
        df = n.storage_units if c == "StorageUnit" else n.generators
        new = df.index[df.carrier.isin(carriers) & df.p_nom_extendable & (df.p_nom == 0)]
        before = df.loc[new, "capital_cost"]
        investment = before - df.loc[new, "carrier"].map(fom)
        assert (investment > 0).all(), "fixed O&M larger than capital cost"
        df.loc[new, "capital_cost"] = before - cut * investment
        rows.append(pd.DataFrame({"carrier": df.loc[new, "carrier"], "before": before,
                                  "after": df.loc[new, "capital_cost"]}))
    n.meta["_itc_applied"] = True
    return pd.concat(rows)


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


def apply(n, workflow, network_path):
    """All our corrections, in order."""
    add_panhandle_corridors(n, workflow, network_path)
    price_gas(n)
    price_transmission(n)
    apply_storage_geothermal_itc(n, Path(workflow))
    age_existing_batteries(n, Path(workflow))
    fresh_egs_profile(n, Path(workflow))
    return n
