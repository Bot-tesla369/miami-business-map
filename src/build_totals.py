"""Read the private database and write the public totals to data/processed/.

    DATALOOM_DB=path/to/master.db python3 src/build_totals.py

Visitors do not need this step: the totals are already in the repository.
The municipality outlines are read from raw/municipalities.geojson next to the database.
"""
import json
import os
import re
import sqlite3
from math import cos, radians, sqrt
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed"
ALL = "All types"
KX, KY = 111.32 * cos(radians(25.7)), 110.75  # km per degree in Miami-Dade
RADIUS = 1 / sqrt(3)  # hexagon 1 km wide


def hex_cell(lat, lon):
    """Id "q_r" of the hexagon that contains the point."""
    x, y = lon * KX, lat * KY
    q = (sqrt(3) / 3 * x - y / 3) / RADIUS
    r = (2 / 3 * y) / RADIUS
    s = -q - r
    rq, rr, rs = round(q), round(r), round(s)
    dq, dr, ds = abs(rq - q), abs(rr - r), abs(rs - s)
    if dq > dr and dq > ds:
        rq = -rr - rs
    elif dr > ds:
        rr = -rq - rs
    return f"{rq}_{rr}"


def hex_center(cell):
    q, r = map(int, cell.split("_"))
    return round(RADIUS * sqrt(3) * (q + r / 2) / KX, 5), round(RADIUS * 1.5 * r / KY, 5)


def protect(groups):
    """Hide type x municipality groups under 5, plus more groups until no hidden total is 1 to 4."""
    shown = groups.businesses >= 5
    changed = True
    while changed:
        changed = False
        for key in ("type", "municipality"):
            for value in groups[key].unique():
                part = groups[key] == value
                hidden = groups.businesses[part & ~shown].sum()
                visible = groups.businesses[part & shown]
                if 0 < hidden < 5 and len(visible):
                    shown[visible.idxmin()] = False
                    changed = True
    return groups[shown]


def simplify(points, tolerance):
    """Douglas-Peucker line simplification."""
    if len(points) < 3:
        return points
    (x1, y1), (x2, y2) = points[0], points[-1]
    length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    best, index = 0, 0
    for i, (x, y) in enumerate(points[1:-1], 1):
        if length:
            d = abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / length
        else:
            d = ((x - x1) ** 2 + (y - y1) ** 2) ** 0.5
        if d > best:
            best, index = d, i
    if best <= tolerance:
        return [points[0], points[-1]]
    return simplify(points[: index + 1], tolerance)[:-1] + simplify(points[index:], tolerance)


def outlines(source):
    """Municipality borders with fewer points, without tiny slivers."""
    shapes = {}
    for feature in json.loads(source.read_text())["features"]:
        if feature["properties"]["NAME"].startswith("UNINCORPORATED"):
            continue  # it is everything outside the cities
        geometry = feature["geometry"]
        polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        for polygon in polygons:
            for ring in polygon:
                lons, lats = [p[0] for p in ring], [p[1] for p in ring]
                if (max(lons) - min(lons)) < 0.006 and (max(lats) - min(lats)) < 0.006:
                    continue
                # Split the closed ring in two halves so the ends of each half differ.
                half = len(ring) // 2
                points = [p[:2] for p in ring]
                thin = simplify(points[: half + 1], 0.0007)[:-1] + simplify(points[half:], 0.0007)
                shapes.setdefault(feature["properties"]["NAME"], []).append(
                    [[round(x, 4), round(y, 4)] for x, y in thin])
    return shapes


def main():
    path = os.environ.get("DATALOOM_DB")
    if not path:
        raise SystemExit("Set DATALOOM_DB to the path of the private database.")
    db = sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)
    db.create_function("hex_cell", 2, hex_cell, deterministic=True)
    parts = re.split(r"^-- name: (\w+)\n", (ROOT / "sql" / "totals.sql").read_text(), flags=re.M)
    queries = dict(zip(parts[1::2], parts[2::2]))
    db.execute(queries.pop("typed"))
    t = {name: pd.read_sql(sql, db) for name, sql in queries.items()}
    OUT.mkdir(parents=True, exist_ok=True)

    by_type = t["by_type"]
    # A chain / independent split with a group under 5 is left empty.
    small = (by_type.chains < 5) | (by_type.businesses - by_type.chains < 5)
    by_type[["chains", "chains_no_website"]] = by_type[["chains", "chains_no_website"]].astype("Int64").mask(small)
    by_type.to_csv(OUT / "by_type.csv", index=False)
    t["by_municipality"].query("businesses >= 5").to_csv(OUT / "by_municipality.csv", index=False)
    protect(t["by_type_municipality"]).to_csv(OUT / "by_type_municipality.csv", index=False)

    cells = pd.concat([t["cells_all"].assign(type=ALL), t["cells_by_type"]])
    cells = cells.merge(t["cells_area"], on="cell")
    cells["lon"], cells["lat"] = zip(*cells.cell.map(hex_center))
    cells[["type", "cell", "lon", "lat", "municipality", "businesses", "no_website"]].to_csv(
        OUT / "cells.csv", index=False)

    steps = pd.read_sql("SELECT step, metric, value FROM run_stats WHERE step IN ('places', 'duplicates', 'chains')", db)
    steps.to_csv(OUT / "cleaning_steps.csv", index=False)

    shapes = outlines(Path(path).parent / "raw" / "municipalities.geojson")
    (OUT / "municipalities.json").write_text(json.dumps(shapes, separators=(",", ":")))
    print(len(by_type), "types,", len(cells), "cell rows,", int(by_type.businesses.sum()), "businesses")


if __name__ == "__main__":
    main()
