"""Rebuild both trend tables from the released season CSV with Python 3.10+."""
import csv
import json
from pathlib import Path
from statistics import linear_regression

data = Path(__file__).resolve().parents[1] / "data"
with (data / "growing_seasons_1995_2024.csv").open(encoding="utf-8", newline="") as source:
    seasons = list(csv.DictReader(source))
regions = sorted({row["region"] for row in seasons})
if len(regions) != 21:
    raise ValueError("Expected 21 regions")
trends = []
for region in regions:
    rows = sorted((r for r in seasons if r["region"] == region), key=lambda r: int(r["year"]))
    years = [int(r["year"]) for r in rows]
    if years != list(range(1995, 2025)):
        raise ValueError(f"Incomplete or duplicated years for {region}")
    fit = linear_regression(years, [float(r["gdd_c"]) for r in rows])
    trends.append(dict(region=region, name=rows[0]["name"], seasons=len(rows),
                       gdd_per_decade=round(10 * fit.slope, 1)))
trends.sort(key=lambda r: -r["gdd_per_decade"])
with (data / "warming_slopes_30yr.csv").open("w", encoding="utf-8", newline="") as target:
    writer = csv.DictWriter(target, fieldnames=trends[0])
    writer.writeheader()
    writer.writerows(trends)
(data / "warming_slopes_30yr.json").write_text(
    json.dumps(trends, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
