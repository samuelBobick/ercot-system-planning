"""Chart styling and the Texas map. Display only: nothing here changes results."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from model import GROUPS, corridors

DATA = Path(__file__).resolve().parent / "data"

COLORS = dict(zip(GROUPS, ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4",
                           "#008300", "#6250d6", "#e34948", "#a3a29b"]))
ZONE_NAMES = {"p48": "Panhandle", "p60": "West", "p61": "West Central", "p62": "Far West",   # map labels only
              "p63": "North (DFW)", "p64": "Central", "p65": "South", "p67": "Houston"}
LABEL_OFFSETS = {"p62": (-6, -12, "right")}           # label placement where the default collides


def label(zone):
    return ZONE_NAMES.get(zone, zone)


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
    buses, links = net.buses[["x", "y"]], net.links
    mean_load = net.loads_t.p_set.mean().groupby(net.loads.bus).sum().reindex(buses.index, fill_value=0)
    for r in TEXAS_OUTLINE:
        ax.fill(r[:, 0], r[:, 1], color="#f4f3ef", ec="#a3a29b", lw=1, zorder=0)
    for r in ZONE_OUTLINES:
        ax.plot(r[:, 0], r[:, 1], color="#c9c8c1", lw=0.7, zorder=0.5)
    x, y = buses.x, buses.y
    for k in corridors(net):
        b0, b1 = links.at[f"{k}_fwd", "bus0"], links.at[f"{k}_fwd", "bus1"]
        ax.plot([x[b0], x[b1]], [y[b0], y[b1]], color="#e4e3dc", lw=1, zorder=1)
        v = gw.get(k, 0)
        if v > 0.05:
            ax.plot([x[b0], x[b1]], [y[b0], y[b1]], color=color, lw=min(1 + 0.5 * v, 16),
                    solid_capstyle="round", zorder=2)
            ax.annotate(f"{v:.1f}", ((x[b0] + x[b1]) / 2, (y[b0] + y[b1]) / 2), fontsize=8, color="#52514e",
                        ha="center", va="center", zorder=4,
                        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    ax.scatter(x, y, s=20 + mean_load / 80, color="#0b0b0b", zorder=3)
    for z in buses.index:
        dx, dy, ha = LABEL_OFFSETS.get(z, (6, 6, "left"))
        ax.annotate(label(z), (x[z], y[z]), xytext=(dx, dy), textcoords="offset points", ha=ha,
                    fontsize=8, color="#0b0b0b")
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
