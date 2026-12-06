"""Our changes to PyPSA-USA's network, applied by apply(). Everything here is a modeling choice.

Data fixes (always on; settings are the constants below):
  - Panhandle corridors: ReEDS files ERCOT's Panhandle (p48) under SPP, so PyPSA-USA leaves it an island. We add
    p48 <-> ERCOT links sized from PyPSA-USA's physical lines x s_max_pu, priced like its add_itls corridors.
  - TAMU lines (24-node network): PyPSA-USA's calibration drops every line inside a zone. We rebuild the lines
    from its physical grid and scale those crossing a ReEDS interface to the ReEDS limit.
  - Fuel running costs: every CCGT, OCGT and coal unit gets fuel_cost * 3.412 / efficiency + vom_cost, from
    PyPSA-USA's own fields (its marginal costs don't match them, e.g. $0/MWh gas in p48).
  - Sunk transmission: existing lines' construction cost is sunk (left out of total cost and the MGA budget);
    they pay O&M only.
  - Existing batteries: PyPSA-USA gives them an infinite life; we give them BATTERY_LIFETIME.
  - EGS: new plants get the EGS_PROFILE_YEAR (fresh-reservoir) availability, not PyPSA-USA's 2050 profile.

Scenario assumptions (analysis.py SCENARIO, recorded in run_settings.yaml; NO_SCENARIO = PyPSA-USA's own):
  - tx_capex_multiplier, tx_fom: new-transmission capital cost multiplier, and transmission fixed O&M.
  - itc_rate, itc_technologies: investment tax credit on the investment part of new batteries' and EGS's cost.
  - lifetimes: existing-fleet lifetimes; merged fossil units are split by per-plant age.
  - prm: planning reserve margin (applied by pypsa_usa.PyPSAUSA with PyPSA-USA's ERM constraint).
"""
import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pypsa
import xarray as xr

PANHANDLE = "p48"
FUEL_CARRIERS = ["CCGT", "OCGT", "coal"]
MMBTU_PER_MWH = 3.412
TX_ANNUITY = (60, 0.044)               # PyPSA-USA's transmission recovery period and WACC (add_itls)
ITC_MONETIZATION = 0.10                # share of a credit lost to monetization (PyPSA-USA's apply_itc)
NO_SCENARIO = dict(tx_capex_multiplier=1.0, tx_fom=0.0, itc_rate=0.0, itc_technologies=[], lifetimes=None, prm=None)
SPLIT_CARRIERS = ["CCGT", "OCGT", "coal", "oil"]     # merged units split by per-plant age
STEAM = "Natural Gas Steam Turbine"                  # EIA technology that gets lifetimes["gas_steam"]
ZONE_SHAPES = Path(__file__).resolve().parent / "data" / "zone_shapes.geojson"
BATTERY_LIFETIME = 20                  # years, existing batteries (new ones already have 20)
EGS_PROFILE_YEAR = 2030                # EGS profile year new EGS gets
COST_FILE = "repo_data/ReEDS_Constraints/transmission/transmission_distance_cost_500kVac_ba.csv"
ITL_FILE = "repo_data/ReEDS_Constraints/transmission/transmission_capacity_init_AC_ba_NARIS2024.csv"
VERSION = "panhandle-corridors-v1+fuel-mc-from-fuel-cost-v2+lifetimes-v1+tx-sunk-v2+itc-investment-only-v2+battery-life20-v1+egs-profile2030-v1+tamu-lines-v1"     # part of the result-cache key: bump when this file changes results


def annuity(years, rate):
    from _helpers import calculate_annuity             # PyPSA-USA's (on sys.path via PyPSAUSA)
    return calculate_annuity(years, rate)


def add_panhandle_corridors(n, workflow, network_path):
    """Add fwd/rev AC links from p48 to every ERCOT zone it has physical lines to but no link."""
    if PANHANDLE not in n.buses.index:
        return
    assert not n.global_constraints.type.str.contains("transmission").any(), \
        "A transmission volume/cost limit is set; these links would sit outside it."
    s = pypsa.Network(network_path.parent / f"elec_s{n.meta['wildcards']['simpl']}.nc")     # pre-clustering
    zone = s.buses.reeds_zone
    lines = s.lines.assign(z0=s.lines.bus0.map(zone), z1=s.lines.bus1.map(zone))
    cross = lines[(lines.z0 == PANHANDLE) ^ (lines.z1 == PANHANDLE)]
    s_nom = cross.s_nom.groupby(cross.z0.where(cross.z1 == PANHANDLE, cross.z1)).sum()
    linked = set(n.links.bus0[n.links.bus1 == PANHANDLE]) | set(n.links.bus1[n.links.bus0 == PANHANDLE])
    s_nom = s_nom[s_nom.index.isin(n.buses.index) & ~s_nom.index.isin(linked)]
    costs = pd.read_csv(workflow / COST_FILE)
    costs = costs[costs.r == PANHANDLE].set_index("rr").reindex(s_nom.index)
    assert costs.length_miles.notna().all(), f"No ReEDS cost entry for {list(s_nom.index[costs.length_miles.isna()])}"
    if s_nom.empty:
        return
    p_nom = s_nom * n.meta["lines"]["s_max_pu"]
    template = n.links[n.links.carrier == "AC"].iloc[0]                  # match PyPSA-USA's other AC links
    usd2023 = costs.USD2004perMW * (314.54 / 188.9)                      # formulas from PyPSA-USA's add_itls
    capital_cost = annuity(60, 0.044) * usd2023 / 2                      # /2: cost split over fwd and rev
    efficiency = 1 - (costs.length_miles / 100) * 0.01
    for direction, b0, b1 in [("fwd", PANHANDLE, None), ("rev", None, PANHANDLE)]:
        n.add("Link", PANHANDLE + "||" + s_nom.index + "_" + direction,
              bus0=s_nom.index if b0 is None else b0, bus1=s_nom.index if b1 is None else b1,
              carrier="AC", p_nom=p_nom.values, p_nom_min=p_nom.values,
              p_nom_max=template.p_nom_max, p_nom_extendable=template.p_nom_extendable,
              p_min_pu=0.0, p_max_pu=1.0, length=(costs.length_miles * 1.6093).values,
              capital_cost=capital_cost.values, efficiency=efficiency.values,
              build_year=template.build_year, lifetime=template.lifetime)


def rebuild_tamu_lines(n, workflow, network_path):
    """TAMU network: physical lines aggregated per node pair, those across a ReEDS interface scaled to its limit."""
    if n.lines.empty or n.meta.get("_tamu_lines"):
        return
    w = n.meta["wildcards"]
    s = pypsa.Network(network_path.parent / f"elec_s{w['simpl']}.nc")             # pre-clustering network
    busmap = pd.read_csv(network_path.parents[2] / "busmaps" / network_path.parent.name /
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
    l["factor"] = l.interface.map((itl_s_nom.reindex(physical.index) / physical).where(calibrated, 1.0))
    in_network = itl.r.isin(zone.values) & itl.rr.isin(zone.values) & (np.maximum(itl.mw_f0, itl.mw_r0) > 0)
    missing = set(itl.interface[in_network]) - set(physical.index)
    assert not missing, f"ReEDS interfaces with no physical line in the network: {sorted(missing)}"

    l["s_nom"], l["b"], l["g"] = l.s_nom * l.factor, l.b * l.factor, l.g * l.factor
    l["x"], l["r"] = l.x / l.factor, l.r / l.factor
    pair = ["||".join(sorted(p)) for p in zip(l.c0, l.c1)]
    agg = l.groupby(pair).agg(s_nom=("s_nom", "sum"), b=("b", "sum"), g=("g", "sum"),
                              x=("x", lambda v: 1 / (1 / v).sum()), r=("r", lambda v: 1 / (1 / v).sum()))
    b0, b1 = agg.index.str.split("||", regex=False).str[0], agg.index.str.split("||", regex=False).str[1]
    xy = n.buses[["x", "y"]]
    length = pypsa.geo.haversine_pts(xy.loc[b0].values, xy.loc[b1].values) * length_factor

    t = n.lines.iloc[0]                                                  # PyPSA-USA's other line attributes
    cost_per_km = (n.lines.capital_cost / n.lines.length).median()
    assert np.allclose(n.lines.capital_cost / n.lines.length, cost_per_km), "lines priced differently per km"
    keep = ["type", "carrier", "v_nom", "s_max_pu", "s_nom_extendable", "build_year", "lifetime",
            "terrain_factor", "num_parallel"]
    extension = t.s_nom_max - t.s_nom                                    # PyPSA-USA: s_nom + lines.max_extension
    assert np.allclose(n.lines.s_nom_max - n.lines.s_nom, extension) and (n.lines.s_nom_min == n.lines.s_nom).all()
    n.remove("Line", n.lines.index)
    n.add("Line", agg.index, bus0=b0, bus1=b1, s_nom=agg.s_nom.values,
          s_nom_min=agg.s_nom.values, s_nom_max=(agg.s_nom + extension).values,
          x=agg.x.values, r=agg.r.values, b=agg.b.values, g=agg.g.values, length=length,
          capital_cost=length * cost_per_km, **{c: t[c] for c in keep if c in t.index})
    n.meta["_tamu_lines"] = True


def price_fuel(n):
    """Every CCGT/OCGT/coal marginal cost = fuel_cost * 3.412 / efficiency + vom_cost. New units take the
    capacity-weighted fuel and VOM of their zone's existing units of that carrier (else Texas's)."""
    g = n.generators
    for carrier in FUEL_CARRIERS:
        units = g.index[g.carrier == carrier]
        assert not units.isin(n.generators_t.marginal_cost.columns).any(), "time-varying marginal costs"
        existing = units[(g.loc[units, "p_nom"] > 0) & g.loc[units, "fuel_cost"].notna()]
        w = g.loc[existing, "p_nom"]

        def weighted(idx):
            return {c: float(np.average(g.loc[idx, c], weights=w[idx])) for c in ("fuel_cost", "vom_cost")}

        texas = weighted(existing)
        by_zone = {b: weighted(idx) for b, idx in existing.groupby(g.loc[existing, "bus"]).items()}
        for i in units:
            ref = by_zone.get(g.at[i, "bus"], texas)
            fuel = g.at[i, "fuel_cost"] if pd.notna(g.at[i, "fuel_cost"]) else ref["fuel_cost"]
            vom = g.at[i, "vom_cost"] if pd.notna(g.at[i, "vom_cost"]) else ref["vom_cost"]
            n.generators.at[i, "marginal_cost"] = fuel * MMBTU_PER_MWH / g.at[i, "efficiency"] + vom


def price_transmission(n, capex_multiplier, fom):
    """Corridor links and lines: capital cost x capex_multiplier; new capacity pays construction + O&M,
    existing capacity O&M only (its construction cost is stored as sunk_capital_cost)."""
    if "sunk_capital_cost" in n.links or "sunk_capital_cost" in n.lines:    # already applied
        return
    a = annuity(*TX_ANNUITY)
    line_capex = n.lines.capital_cost / a * capex_multiplier            # overnight $/MW of s_nom
    n.lines["sunk_capital_cost"] = a * line_capex
    n.lines["capital_cost"] = (a + fom) * line_capex
    links = n.links.index[n.links.index.astype(str).str.endswith(("_fwd", "_rev"))]
    capex = n.links.loc[links, "capital_cost"] / a * capex_multiplier   # overnight $/MW, per direction
    n.links["sunk_capital_cost"] = 0.0
    n.links.loc[links, "capital_cost"] = (a + fom) * capex
    n.links.loc[links, "sunk_capital_cost"] = a * capex


def sunk_cost(n):
    """$/yr of construction cost on existing transmission that price_transmission() treats as sunk."""
    total = 0.0
    if "sunk_capital_cost" in n.links:
        total += float((n.links.sunk_capital_cost.fillna(0) * n.links.p_nom).sum())
    if "sunk_capital_cost" in n.lines:
        total += float((n.lines.sunk_capital_cost.fillna(0) * n.lines.s_nom).sum())
    return total


def storage_geothermal_fom(n, workflow, carriers):
    """Fixed O&M ($/MW-yr) inside the capital_cost of new batteries (ATB) and EGS (PyPSA-USA's supply curve)."""
    meta = n.meta
    run, year, atb = meta["run"]["name"], int(n.investment_periods[0]), meta["costs"]["atb"]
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
    """Cut the investment part of new batteries' and EGS's capital_cost by the ITC, after monetization."""
    if n.meta.get("_itc_applied") or not rate or not technologies:
        return
    supported = set(n.storage_units.carrier[n.storage_units.carrier.str.contains("battery")]) | {"EGS"}
    assert set(technologies) <= supported, f"ITC is implemented for batteries and EGS only, not {set(technologies) - supported}"
    assert not any(n.meta["costs"].get("itc_modifier", {}).get(c, 0) for c in technologies), \
        "PyPSA-USA's itc_modifier is also set for these carriers: the credit would count twice"
    fom = storage_geothermal_fom(n, workflow, technologies)
    for df in (n.storage_units, n.generators):
        new = df.index[df.carrier.isin(technologies) & df.p_nom_extendable & (df.p_nom == 0)]
        investment = df.loc[new, "capital_cost"] - df.loc[new, "carrier"].map(fom)
        assert (investment > 0).all(), "fixed O&M larger than capital cost"
        df.loc[new, "capital_cost"] -= (1 - ITC_MONETIZATION) * rate * investment
    n.meta["_itc_applied"] = True


def node_shapes(n, network_path):
    """Shapes of the model's nodes: the ReEDS zones, or a TAMU network's clustered onshore regions."""
    if set(n.buses.index) <= {"p48", "p60", "p61", "p62", "p63", "p64", "p65", "p67"}:
        return ZONE_SHAPES
    w = n.meta["wildcards"]
    return (network_path.parents[2] / "geospatial" / network_path.parent.name /
            f"regions_onshore_s{w['simpl']}_{w['clusters']}.geojson")


def plant_ages(workflow, carriers, shapes):
    """PyPSA-USA's existing and proposed plants of `carriers`, with the node they're in, build and retirement year."""
    p = pd.read_csv(workflow / "resources" / "powerplants" / "powerplants.csv", low_memory=False)
    p = p[p.carrier.isin(carriers) & p.operational_status.isin(["existing", "proposed"])]
    zones = gpd.read_file(shapes)
    zones = (zones.set_crs(4326, allow_override=True) if Path(shapes) == ZONE_SHAPES else zones.to_crs(4326))
    pts = gpd.GeoDataFrame(p, geometry=gpd.points_from_xy(p.longitude, p.latitude), crs=4326)
    p = pd.DataFrame(gpd.sjoin(pts, zones[["name", "geometry"]], how="inner", predicate="within")).rename(columns={"name": "zone"})
    p["build"] = p.build_year.fillna(pd.to_datetime(p.current_planned_generator_operating_date, errors="coerce").dt.year)
    p["retire"] = pd.to_datetime(p.planned_generator_retirement_date, errors="coerce").dt.year
    return p[["zone", "carrier", "technology_description", "p_nom", "build", "retire"]].dropna(subset=["build"])


def apply_lifetimes(n, workflow, lifetimes, shapes):
    """Existing-fleet lifetimes. Each merged fossil unit is split into the plants past their lifetime (or EIA
    retirement date) by the model year and those still in service; other technologies just get the lifetime."""
    if not lifetimes or n.meta.get("_lifetimes") == lifetimes:
        return
    year = int(n.investment_periods[-1])
    carriers = [c for c in SPLIT_CARRIERS if c in lifetimes]
    plants = plant_ages(workflow, carriers, shapes)
    plants["life"] = plants.carrier.map(lifetimes).where(plants.technology_description != STEAM,
                                                          lifetimes.get("gas_steam", lifetimes.get("OCGT")))
    plants["end"] = plants.build + plants.life
    plants["retires"] = (plants.end <= year) | (plants.retire <= year)

    def vintage(d):   # capacity-weighted build year, and lifetime so that build + lifetime = weighted end year
        build = int(round(np.average(d.build, weights=d.p_nom)))
        return build, float(np.average(d.end, weights=d.p_nom)) - build

    g = n.generators
    for i in g.index[g.carrier.isin(carriers) & (g.p_nom > 0)]:
        zone, carrier = g.at[i, "bus"], g.at[i, "carrier"]
        z = plants[(plants.zone == zone) & (plants.carrier == carrier)]
        if z.empty:
            n.generators.at[i, "lifetime"] = lifetimes[carrier]
            continue
        parts = {k: d for k, d in z.groupby("retires")}
        share_old = parts[True].p_nom.sum() / z.p_nom.sum() if True in parts else 0.0
        total = {c: g.at[i, c] for c in ("p_nom", "p_nom_max", "p_nom_min")}
        if share_old > 0:
            old = f"{i} past lifetime"
            row = n.generators.loc[i].copy()
            for c, v in total.items():
                row[c] = v * share_old if np.isfinite(v) else v
            row["build_year"], row["lifetime"] = vintage(parts[True])
            if row["build_year"] + row["lifetime"] > year:   # retired by an EIA planned date, not by age
                row["lifetime"] = year - row["build_year"]
            n.generators.loc[old] = row
            for df in n.generators_t.values():
                if i in df.columns:
                    df[old] = df[i]
        if share_old < 1:
            for c, v in total.items():
                n.generators.at[i, c] = v * (1 - share_old) if np.isfinite(v) else v
            n.generators.at[i, "build_year"], n.generators.at[i, "lifetime"] = vintage(parts[False])
        else:
            n.generators.drop(i, inplace=True)
            for df in n.generators_t.values():
                df.drop(columns=[i], errors="ignore", inplace=True)
    for c in ("onwind", "solar", "biomass", "nuclear", "hydro"):
        if c in lifetimes:
            idx = n.generators.index[(n.generators.carrier == c) & (n.generators.p_nom > 0)]
            n.generators.loc[idx, "lifetime"] = lifetimes[c]
    if "battery" in lifetimes:
        s = n.storage_units
        n.storage_units.loc[s.index[s.carrier.str.contains("battery") & (s.p_nom > 0)], "lifetime"] = lifetimes["battery"]
    n.meta["_lifetimes"] = dict(lifetimes)


def age_existing_batteries(n, workflow):
    """Existing batteries get BATTERY_LIFETIME and the latest in-service year of any battery in their states."""
    s = n.storage_units
    existing = s.index[s.carrier.str.contains("battery") & (s.p_nom > 0)]
    if existing.empty or (s.loc[existing, "lifetime"] == BATTERY_LIFETIME).all():
        return
    plants = pd.read_csv(workflow / "resources" / "powerplants" / "powerplants.csv", low_memory=False)
    b = plants[(plants.carrier == "battery") & plants.state.isin(set(n.buses.reeds_state.dropna()))]
    planned = pd.to_datetime(b.current_planned_generator_operating_date, errors="coerce").dt.year
    n.storage_units.loc[existing, "build_year"] = int(b.build_year.fillna(planned).max())
    n.storage_units.loc[existing, "lifetime"] = BATTERY_LIFETIME


def fresh_egs_profile(n, workflow):
    """New EGS gets PyPSA-USA's EGS_PROFILE_YEAR profile, moved to the model year and averaged per snapshot."""
    egs = n.generators.index[n.generators.carrier == "EGS"]
    if egs.empty or n.meta.get("_egs_profile_year") == EGS_PROFILE_YEAR:
        return
    meta, year = n.meta, EGS_PROFILE_YEAR
    run, interconnect, simpl = meta["run"]["name"], meta["wildcards"]["interconnect"], meta["wildcards"]["simpl"]
    prof = xr.open_dataset(workflow / "resources" / run / "profiles" / interconnect
                           / f"profile_EGS_s{simpl}.nc").capacity_factor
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
    n.generators_t.p_max_pu.loc[:, egs] = pd.DataFrame(out, index=n.snapshots).values
    n.meta["_egs_profile_year"] = EGS_PROFILE_YEAR


def apply(n, workflow, network_path, scenario=None):
    """All data fixes, plus the scenario's assumptions (analysis.py SCENARIO; None = NO_SCENARIO)."""
    sc = {**NO_SCENARIO, **(scenario or {})}
    assert set(sc) == set(NO_SCENARIO), f"unknown scenario keys: {set(sc) - set(NO_SCENARIO)}"
    workflow, network_path = Path(workflow), Path(network_path)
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
