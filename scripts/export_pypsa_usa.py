"""Export the map outlines used by analysis.ipynb from a PyPSA-USA run into data/.

Everything else the analysis needs is read directly from PyPSA-USA's built network.
Run with the PyPSA-USA environment:

    pypsa-usa/.venv/bin/python scripts/export_pypsa_usa.py
"""
from pathlib import Path

import geopandas as gpd
import yaml

REPO = Path(__file__).resolve().parents[1]
cfg = yaml.safe_load((REPO / "config/config.ercot.yaml").read_text())
sc = {**cfg["scenario"], **yaml.safe_load((REPO / "config/notebook_settings.yaml").read_text())["scenario"]}
GEO = REPO / "pypsa-usa/workflow/resources" / cfg["run"]["name"] / "geospatial" / sc["interconnect"][0]
OUT = REPO / "data"
OUT.mkdir(exist_ok=True)

for src, dst in [("state_boundaries.geojson", "texas_outline.geojson"),          # whole state
                 (f"regions_onshore_s{sc['simpl'][0]}_{sc['clusters'][0]}.geojson", "zone_shapes.geojson")]:      # the 8 model zones
    shp = gpd.read_file(GEO / src)[["name", "geometry"]].to_crs(4326)
    shp["geometry"] = shp.geometry.simplify(0.02, preserve_topology=True)        # display only
    shp.to_file(OUT / dst, driver="GeoJSON", COORDINATE_PRECISION=3)
    print("wrote", OUT / dst)
