"""Rebuild statistical trend tables from data/growing_seasons_1995_2024.csv.

Zero external dependencies (Python 3.10+ standard library only).
Computes both parametric OLS (slope/decade, 95% CI, two-tailed Student-t p-value, R^2)
and non-parametric Theil-Sen median slope + Mann-Kendall two-tailed p-value (tie-corrected).
Enforces LF line endings on all outputs.
"""

from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path


def _normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _student_t_two_tailed_p(t_abs: float, df: int) -> float:
    """Accurate two-tailed p-value for Student's t via Simpson integration of PDF."""
    if t_abs <= 0.0:
        return 1.0
    c = math.gamma((df + 1.0) / 2.0) / (math.sqrt(df * math.pi) * math.gamma(df / 2.0))
    n = 4000
    h = t_abs / n
    s = 1.0 + (1.0 + (t_abs * t_abs) / df) ** (-(df + 1.0) / 2.0)
    for i in range(1, n):
        x = i * h
        f = (1.0 + (x * x) / df) ** (-(df + 1.0) / 2.0)
        s += (4.0 if i % 2 == 1 else 2.0) * f
    area = c * s * h / 3.0
    return max(0.0, min(1.0, 1.0 - 2.0 * area))


def _t_crit_975(df: int) -> float:
    """Two-tailed 95% critical t-value (df=28 exact = 2.04840714)."""
    if df == 28:
        return 2.048407141795244
    # Binary search fallback for any df
    lo, hi = 1.5, 5.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if _student_t_two_tailed_p(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def analyze_region(years: list[int], values: list[float]) -> dict:
    n = len(years)
    mx = sum(years) / n
    my = sum(values) / n
    sxx = sum((x - mx) ** 2 for x in years)
    sxy = sum((x - mx) * (y - my) for x, y in zip(years, values))
    syy = sum((y - my) ** 2 for y in values)
    slope = sxy / sxx
    intercept = my - slope * mx
    sse = sum((y - (intercept + slope * x)) ** 2 for x, y in zip(years, values))
    df = n - 2
    se_slope = math.sqrt((sse / df) / sxx)
    t_stat = slope / se_slope if se_slope > 0 else 0.0
    p_ols = _student_t_two_tailed_p(abs(t_stat), df)
    t_crit = _t_crit_975(df)
    ci_lo = (slope - t_crit * se_slope) * 10.0
    ci_hi = (slope + t_crit * se_slope) * 10.0
    r2 = (sxy * sxy) / (sxx * syy) if (sxx > 0 and syy > 0) else 0.0

    slopes: list[float] = []
    S = 0
    for i in range(n):
        for j in range(i + 1, n):
            dy = values[j] - values[i]
            slopes.append(dy / (years[j] - years[i]))
            if dy > 0:
                S += 1
            elif dy < 0:
                S -= 1
    slopes.sort()
    m = len(slopes)
    ts_slope = slopes[m // 2] if m % 2 == 1 else 0.5 * (slopes[m // 2 - 1] + slopes[m // 2])

    counts: dict[float, int] = defaultdict(int)
    for y in values:
        counts[y] += 1
    tie_term = sum(t * (t - 1) * (2 * t + 5) for t in counts.values() if t > 1)
    var_S = (n * (n - 1) * (2 * n + 5) - tie_term) / 18.0
    if S > 0:
        Z = (S - 1.0) / math.sqrt(var_S)
    elif S < 0:
        Z = (S + 1.0) / math.sqrt(var_S)
    else:
        Z = 0.0
    p_mk = 2.0 * (1.0 - _normal_cdf(abs(Z)))

    sig_ols = p_ols < 0.05
    sig_mk = p_mk < 0.05
    if sig_ols and sig_mk:
        note = "Significant warming trend (p < 0.05 under both OLS and Mann-Kendall)"
    elif sig_ols and not sig_mk:
        note = "Significant under OLS (p < 0.05) but not Mann-Kendall; interpret with 95% CI"
    elif not sig_ols and sig_mk:
        note = "Borderline: non-significant under OLS (p >= 0.05) but significant under Mann-Kendall"
    else:
        note = "Not statistically significant at alpha = 0.05 under either OLS or Mann-Kendall (high interannual variance)"

    return {
        "ols_slope_per_decade": round(slope * 10.0, 1),
        "ols_ci95_low": round(ci_lo, 1),
        "ols_ci95_high": round(ci_hi, 1),
        "ols_p_value": round(p_ols, 4),
        "theil_sen_slope_per_decade": round(ts_slope * 10.0, 1),
        "mann_kendall_p_value": round(p_mk, 4),
        "significant_at_005_ols": sig_ols,
        "significant_at_005_mk": sig_mk,
        "significance_note": note,
        "r_squared": round(r2, 4),
    }


def main() -> None:
    data = Path(__file__).resolve().parents[1] / "data"
    with (data / "growing_seasons_1995_2024.csv").open(encoding="utf-8", newline="") as source:
        seasons = list(csv.DictReader(source))
    regions = sorted({row["region"] for row in seasons})
    if len(regions) != 21:
        raise ValueError(f"Expected 21 regions, got {len(regions)}")

    csv_rows: list[dict] = []
    json_rows: list[dict] = []
    for region in regions:
        rows = sorted((r for r in seasons if r["region"] == region), key=lambda r: int(r["year"]))
        years = [int(r["year"]) for r in rows]
        if years != list(range(1995, 2025)):
            raise ValueError(f"Incomplete or duplicated years for {region}")
        st = analyze_region(years, [float(r["gdd_c"]) for r in rows])
        csv_rows.append({
            "region": region,
            "ols_slope_per_decade": st["ols_slope_per_decade"],
            "ols_ci95_low": st["ols_ci95_low"],
            "ols_ci95_high": st["ols_ci95_high"],
            "ols_p_value": st["ols_p_value"],
            "theil_sen_slope_per_decade": st["theil_sen_slope_per_decade"],
            "mann_kendall_p_value": st["mann_kendall_p_value"],
            "significant_at_005_ols": str(st["significant_at_005_ols"]).lower(),
            "significant_at_005_mk": str(st["significant_at_005_mk"]).lower(),
            "significance_note": st["significance_note"],
        })
        json_rows.append({
            "region": region,
            "name": rows[0]["name"],
            "seasons": len(rows),
            "gdd_per_decade": st["ols_slope_per_decade"],
            **st,
        })

    csv_rows.sort(key=lambda r: -float(r["ols_slope_per_decade"]))
    json_rows.sort(key=lambda r: -float(r["ols_slope_per_decade"]))

    fields = [
        "region",
        "ols_slope_per_decade",
        "ols_ci95_low",
        "ols_ci95_high",
        "ols_p_value",
        "theil_sen_slope_per_decade",
        "mann_kendall_p_value",
        "significant_at_005_ols",
        "significant_at_005_mk",
        "significance_note",
    ]
    with (data / "warming_slopes_30yr.csv").open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(csv_rows)
    (data / "warming_slopes_30yr.json").write_text(
        json.dumps(json_rows, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Reproduced 21-region statistical warming slopes (LF).")


if __name__ == "__main__":
    main()
