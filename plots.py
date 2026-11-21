"""Chart styling and the Texas map. Display only: nothing here changes results."""
import json
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from model import GROUPS, corridor_table

DATA = Path(__file__).resolve().parent / "data"

COLORS = dict(zip(GROUPS, ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4",
                           "#008300", "#6250d6", "#e34948", "#a3a29b"]))
ZONE_NAMES = {"p48": "Panhandle", "p60": "West", "p61": "West Central", "p62": "Far West",   # map labels only
              "p63": "North (DFW)", "p64": "Central", "p65": "South", "p67": "Houston"}
ZONE_SHORT = {"p48": "PH", "p60": "W", "p61": "WC", "p62": "FW", "p63": "N", "p64": "C", "p65": "S", "p67": "H"}
LABEL_OFFSETS = {"p62": (-6, -12, "right")}           # label placement where the default collides


def _node(bus):
    """(zone, node number from 1) of a TAMU-network node such as "p630 3" (zone p63, sub-network 0, cluster 3)."""
    m = re.fullmatch(r"(p\d\d)\d*\s+(\d+)", bus)
    return (m[1], int(m[2]) + 1) if m else (bus, None)


def label(zone):
    """Zone name; a TAMU-network node gets its zone's name and number ("p630 3" -> "North (DFW) 4")."""
    z, i = _node(zone)
    return ZONE_NAMES.get(z, z) + (f" {i}" if i else "")


def zone_of(bus):
    """ReEDS zone of a node ("p630 3" -> "p63"; "p63" -> "p63")."""
    return _node(bus)[0]


def short_label(bus):
    """Map label for a TAMU-network node ("p630 3" -> "N4")."""
    z, i = _node(bus)
    return f"{ZONE_SHORT.get(z, z)}{i}" if i else label(bus)


def corridor_label(k):
    a, b = k.split("||")
    return f"{label(a)} – {label(b)}"


def style(ax, axis="x"):
    ax.grid(axis=axis, alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)


def _rings(path):
    """Outer rings of each Polygon / MultiPolygon in a GeoJSON file, as (lon, lat) arrays."""
    for feat in json.load(open(path))["features"]:
        geom = feat["geometry"]
        for poly in ([geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]):
            yield np.array(poly[0])


TEXAS_OUTLINE = list(_rings(DATA / "texas_outline.geojson"))
ZONE_OUTLINES = list(_rings(DATA / "zone_shapes.geojson"))


def draw_grid(ax, net, gw, color, title):
    """Texas and zone outlines; zones sized by mean demand; corridor width proportional to `gw` (GW per corridor)."""
    buses, corr = net.buses[["x", "y"]], corridor_table(net)
    mean_load = net.loads_t.p_set.mean().groupby(net.loads.bus).sum().reindex(buses.index, fill_value=0)
    for r in TEXAS_OUTLINE:
        ax.fill(r[:, 0], r[:, 1], color="#f4f3ef", ec="#a3a29b", lw=1, zorder=0)
    for r in ZONE_OUTLINES:
        ax.plot(r[:, 0], r[:, 1], color="#c9c8c1", lw=0.7, zorder=0.5)
    x, y = buses.x, buses.y
    many = len(buses) > 12                                # TAMU network: smaller dots and labels
    for k, b0, b1 in zip(corr.index, corr.bus0, corr.bus1):
        ax.plot([x[b0], x[b1]], [y[b0], y[b1]], color="#e4e3dc", lw=1, zorder=1)
        v = gw.get(k, 0)
        if v > 0.05:
            ax.plot([x[b0], x[b1]], [y[b0], y[b1]], color=color, lw=min(1 + 0.5 * v, 16),
                    solid_capstyle="round", zorder=2)
            ax.annotate(f"{v:.1f}", ((x[b0] + x[b1]) / 2, (y[b0] + y[b1]) / 2), fontsize=6 if many else 8,
                        color="#52514e",
                        ha="center", va="center", zorder=4,
                        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    ax.scatter(x, y, s=(8 if many else 20) + mean_load / (200 if many else 80), color="#0b0b0b", zorder=3)
    for z in buses.index:
        dx, dy, ha = LABEL_OFFSETS.get(z, (6, 6, "left"))
        ax.annotate(short_label(z) if many else label(z), (x[z], y[z]), xytext=(dx, dy),
                    textcoords="offset points", ha=ha, fontsize=6 if many else 8, color="#0b0b0b")
    ax.set_title(title, fontsize=10)
    ax.set_aspect(1.15)
    ax.axis("off")


def range_bars(ax, lo, hi, point, labels, colors, lw=10, ms=8):
    """One horizontal min–max bar per row, with a black dot at the least-cost value."""
    for i, (a, b, p, c) in enumerate(zip(lo, hi, point, colors)):
        ax.plot([a, b], [i, i], color=c, lw=lw, solid_capstyle="butt")
        ax.plot(p, i, "o", color="black", ms=ms)
    ax.set_yticks(range(len(labels)), labels)
    ax.invert_yaxis()
    style(ax)


def zone_builds(new_by_zone, title="Least-cost 2050: new capacity by zone"):
    """Stacked new-capacity bars, one row per zone (DataFrame: zones x technology groups, GW)."""
    df = new_by_zone.loc[:, new_by_zone.sum() > 0.05].rename(index=label)
    df = df.loc[df.sum(axis=1).sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=(8, 0.45 * len(df) + 1.2))
    if df.empty:
        ax.text(0.5, 0.5, "No new capacity", ha="center", va="center", transform=ax.transAxes)
    else:
        df.plot.barh(stacked=True, color=COLORS, ax=ax, width=0.7, edgecolor="white", lw=2)
        ax.legend(frameon=False, bbox_to_anchor=(1, 1))
    ax.invert_yaxis()
    ax.set_xlabel("New capacity (GW)")
    ax.set_xlim(left=0)
    ax.set_ylabel("")
    ax.set_title(title)
    style(ax)
    return fig


def stacked_builds(cases, title, height):
    """Stacked new-capacity bars, one row per case (DataFrame: cases x technology groups, GW)."""
    cases = cases.loc[:, cases.sum() > 0.05]
    ax = cases.plot.barh(stacked=True, color=COLORS, figsize=(8, height), width=0.7, edgecolor="white", lw=2)
    ax.invert_yaxis()
    ax.set_xlabel("New capacity (GW)")
    ax.set_title(title)
    ax.legend(frameon=False, bbox_to_anchor=(1, 1))
    ax.spines[["top", "right"]].set_visible(False)
    return cases


# ---------------------------------------------------------------- notebook figures
def existing_transfer_gw(net):
    """Today's transfer limit per corridor (GW, larger of the two directions)."""
    t = corridor_table(net)
    rev = net.links.p_nom.reindex(t.element.str.replace("_fwd", "_rev").values).fillna(0).values
    return dict(zip(t.index, np.maximum(t.mw.values, rev) / 1e3))


def grid_pair(net, left, right):
    """Two Texas maps side by side. `left`/`right`: (gw per corridor, color, title)."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    for ax, (gw, color, title) in zip(axes, [left, right]):
        draw_grid(ax, net, gw, color, title)
    fig.tight_layout()
    return fig


def capacity_bars(r, title="Least-cost 2050: existing kept (light) + new (solid)\n"
                              "dashed = today; grey outline = today's plants still in service in 2050"):
    """Per technology group: today's capacity (dashed outline), the part of it not yet past its lifetime
    (grey outline), existing kept (light), new (solid)."""
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for i, t in enumerate(GROUPS):
        ax.barh(i, r["existing"][t], color="none", edgecolor="#a3a29b", lw=1, ls="--")
        ax.barh(i, r["existing"][t] - r["retired_age"][t], color="none", edgecolor="#6b6a64", lw=1.2)
        ax.barh(i, r["kept"][t], color=COLORS[t], alpha=0.35, edgecolor="white", lw=2)
        ax.barh(i, r["new"][t], left=r["kept"][t], color=COLORS[t], edgecolor="white", lw=2)
    ax.set_yticks(range(len(GROUPS)), GROUPS)
    ax.invert_yaxis()
    ax.set_xlabel("Capacity (GW)")
    ax.set_title(title)
    style(ax)
    return fig


def tech_ranges(rng, tx_rng, point, tx_point, techs, tech_colors, slack, zoom=()):
    """MGA min–max new capacity per technology, plus total new transmission below.
    `zoom`: technologies that also get their own panel, each on its own x-axis."""
    n = max(len(zoom), 1)
    fig = plt.figure(figsize=(7, 6 + 1.6 * bool(zoom)))
    gs = fig.add_gridspec(3, n, height_ratios=[len(techs), 1.4 if zoom else 0.001, 1.4])
    ax, ax2 = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[2, :])
    range_bars(ax, rng["min"], rng["max"], point, techs, tech_colors)
    ax.set_xlabel("New capacity (GW)")
    ax.set_title(f"Near-optimal ranges at {100 * slack:.2g}% cost slack (● = least cost)")
    for j, t in enumerate(zoom):
        i = list(techs).index(t)
        az = fig.add_subplot(gs[1, j])
        range_bars(az, [rng["min"].iloc[i]], [rng["max"].iloc[i]], [point[i]], [t], [tech_colors[i]])
        az.set_xlabel("New capacity (GW)")
    range_bars(ax2, [tx_rng[0]], [tx_rng[1]], [tx_point], ["transmission"], ["#52514e"])
    ax2.set_xlabel("New transmission (TW-km)")
    fig.tight_layout()
    return fig


def slack_sweep(slacks_pct, lo, hi, quantity="New transmission (TW-km)", color="#2a78d6"):
    """Feasible band of a quantity (default: new transmission, TW-km) as cost slack grows."""
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.fill_between(slacks_pct, lo, hi, color=color, alpha=0.3, lw=0)
    ax.plot(slacks_pct, lo, color=color, lw=2)
    ax.plot(slacks_pct, hi, color=color, lw=2)
    ax.set_xlabel("Cost slack (% above least cost)")
    ax.set_ylabel(quantity)
    ax.set_title(f"Feasible range of {quantity.split(' (')[0].lower()} vs. cost slack")
    style(ax, "both")
    return fig


def corridor_ranges(corr_rng, slack):
    """MGA min–max new capacity per corridor (DataFrame with min, max, least cost; index = corridor)."""
    fig, ax = plt.subplots(figsize=(7, max(4.5, 0.22 * len(corr_rng) + 1)))
    range_bars(ax, corr_rng["min"], corr_rng["max"], corr_rng["least cost"],
               [corridor_label(k) for k in corr_rng.index], ["#2a78d6"] * len(corr_rng), lw=9, ms=7)
    ax.set_xlabel("New capacity (GW)")
    ax.set_title(f"Near-optimal expansion by corridor at {slack:.0%} slack (● = least cost)")
    return fig


def near_opt_space(pts, lc_point, slack, color="#2a78d6"):
    """Pairwise 2-D views of a sampled near-optimal space: points, their convex hull, least cost.
    pts: DataFrame (one row per MGA solve, one column per axis); lc_point: Series (axis -> value)."""
    from itertools import combinations
    from scipy.spatial import ConvexHull, QhullError

    pairs = list(combinations(pts.columns, 2))
    fig, axes = plt.subplots(1, len(pairs), figsize=(4.2 * len(pairs), 4))
    for ax, (x, y) in zip(np.atleast_1d(axes), pairs):
        xy = pts[[x, y]].to_numpy()
        try:
            hull = ConvexHull(xy)
            ring = np.append(hull.vertices, hull.vertices[0])
            ax.fill(xy[ring, 0], xy[ring, 1], color=color, alpha=0.2, lw=0)
            ax.plot(xy[ring, 0], xy[ring, 1], color=color, lw=1.5)
        except (QhullError, ValueError):     # points on a line or a single point: no area to draw
            pass
        ax.plot(xy[:, 0], xy[:, 1], ".", color=color, ms=5)
        ax.plot(lc_point[x], lc_point[y], "o", color="black", ms=8)
        ax.set_xlabel(x)
        ax.set_ylabel(y)
        style(ax, "both")
    fig.suptitle(f"Near-optimal space at {100 * slack:.2g}% cost slack: {len(pts)} MGA solves (● = least cost)")
    fig.tight_layout()
    return fig
