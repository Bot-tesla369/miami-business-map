"""Build docs/index.html and docs/hero.json from the public totals.

    python3 src/build_dashboard.py
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"


def main():
    by_type = pd.read_csv(DATA / "by_type.csv")
    towns = pd.read_csv(DATA / "by_municipality.csv")
    both = pd.read_csv(DATA / "by_type_municipality.csv")
    cells = pd.read_csv(DATA / "cells.csv")

    types = ["All types"] + list(by_type.type)
    names = list(towns.municipality)
    total = [int(by_type.businesses.sum()), int(by_type.no_website.sum())]
    data = {
        "types": types,
        "towns": names,
        # [businesses, no_website] for each type
        "totals": [total] + by_type[["businesses", "no_website"]].values.tolist(),
        # for each type: [town, businesses, no_website]
        "byTown": [[[names.index(r.municipality), r.businesses, r.no_website] for r in towns.itertuples()]] + [
            [[names.index(r.municipality), r.businesses, r.no_website] for r in both[both.type == t].itertuples()]
            for t in types[1:]],
        # one row per hexagon: [lon, lat, town]; then for each type: [hexagon, businesses, no_website]
    }
    places = cells.drop_duplicates("cell")[["cell", "lon", "lat", "municipality"]]
    index = {cell: i for i, cell in enumerate(places.cell)}
    data["cells"] = [[r.lon, r.lat, names.index(r.municipality)] for r in places.itertuples()]
    data["byCell"] = [[[index[r.cell], r.businesses, r.no_website] for r in cells[cells.type == t].itertuples()]
                      for t in types]
    data["shapes"] = json.loads((DATA / "municipalities.json").read_text())

    html = (ROOT / "src" / "dashboard.html").read_text()
    html = html.replace("__DATA__", json.dumps(data, separators=(",", ":")))
    (ROOT / "docs" / "index.html").write_text(html)

    everything = cells[cells.type == "All types"].sort_values("businesses", ascending=False).head(700)
    hero = {
        "cells": [[r.lon, r.lat, r.businesses] for r in everything.itertuples()],
        "types": by_type[["type", "businesses"]].values.tolist(),
        "total": total[0],
        "no_website_share": round(total[1] / total[0], 4),
    }
    (ROOT / "docs" / "hero.json").write_text(json.dumps(hero, separators=(",", ":")))
    print(f"index.html {len(html) / 1000:.0f} KB, hero cells {len(hero['cells'])}")


if __name__ == "__main__":
    main()
