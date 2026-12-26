"""Generate publication-grade 300 DPI PNG and vector SVG figures from released data.

Zero browser screenshots or frontend UI chrome. Uses Flavoria's archival quiet-luxury
mineral & terracotta palette directly via matplotlib.

Outputs:
  - figures/vintage-matrix.png (300 DPI) & figures/vintage-matrix.svg
  - figures/burgundy-drift.png (300 DPI) & figures/burgundy-drift.svg
"""

from __future__ import annotations

import csv
import json
import math
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[1]
DATA_DIR = REPO / "data"
FIG_DIR = REPO / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Flavoria archival palette (DESIGN.md)
BG = "#F7F4EE"
PAPER = "#FCFBF8"
INK = "#181614"
MUTED = "#6F6860"
RULE = "#D8D1C5"
BURGUNDY = "#6A222A"
SLATE = "#465E68"

TIER_COLORS = {
    "cool": ("#D7E0E3", "#263E47"),
    "classic": ("#EAE4D7", "#3B3630"),
    "warm": ("#E2C89E", "#563D1A"),
    "extreme": ("#B85A4B", "#FCFBF8"),
}


def robust_scale(values: list[float]) -> tuple[float, float]:
    med = statistics.median(values)
    mad = statistics.median([abs(v - med) for v in values])
    scale = 1.4826 * mad
    if scale <= 1e-6:
        scale = statistics.pstdev(values)
    if scale <= 1e-6:
        scale = 1.0
    return med, scale


def classify(zg: float, zr: float, hd_diff: float) -> str:
    if zg >= 1.45 or zg <= -1.65 or zr >= 1.85 or zr <= -1.75 or (zg >= 1.05 and hd_diff >= 8):
        return "extreme"
    if zg >= 0.52:
        return "warm"
    if zg <= -0.52:
        return "cool"
    return "classic"


def load_all():
    with (DATA_DIR / "growing_seasons_1995_2024.csv").open("r", encoding="utf-8", newline="") as f:
        seasons = list(csv.DictReader(f))
    slopes = json.loads((DATA_DIR / "warming_slopes_30yr.json").read_text("utf-8"))
    slope_by_id = {s["region"]: s for s in slopes}

    by_reg: dict[str, list[dict]] = {}
    for r in seasons:
        by_reg.setdefault(r["region"], []).append({
            "region": r["region"],
            "name": r["name"],
            "hemisphere": r["hemisphere"],
            "year": int(r["year"]),
            "gdd_c": float(r["gdd_c"]),
            "rain_mm": float(r["rain_mm"]),
            "harvest_rain_mm": float(r["harvest_rain_mm"]),
            "heat_days_gt35": int(r["heat_days_gt35"]),
        })
    for rows in by_reg.values():
        rows.sort(key=lambda x: x["year"])
    return by_reg, slopes, slope_by_id


def plot_vintage_matrix(by_reg: dict[str, list[dict]], slopes: list[dict]) -> None:
    years_recent = list(range(2015, 2025))
    ordered_rids = [s["region"] for s in slopes]  # sorted steepest to shallowest

    fig, ax = plt.subplots(figsize=(11.2, 8.6), facecolor=BG)
    ax.set_facecolor(BG)

    n_rows = len(ordered_rids)
    n_cols = len(years_recent)

    ax.set_xlim(-2.9, n_cols + 1.55)
    ax.set_ylim(-1.1, n_rows + 1.55)
    ax.axis("off")

    # Title block
    ax.text(
        -2.85, n_rows + 1.15,
        "Global Wine Climate Vintage Matrix (2015–2024)",
        fontsize=15.5, fontweight="bold", fontfamily="serif", color=INK, va="bottom",
    )
    ax.text(
        -2.85, n_rows + 0.62,
        "GDD departures (°C·days) from each region's 1995–2024 median · Dual-track ECMWF ERA5-Land 0.1° (temp) + ERA5 0.25° (precip)",
        fontsize=8.8, color=MUTED, va="bottom",
    )

    # Column headers
    for c, yr in enumerate(years_recent):
        ax.text(c + 0.5, n_rows + 0.18, str(yr), ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=INK, fontfamily="monospace")
    ax.text(n_cols + 0.78, n_rows + 0.18, "30-yr OLS\n(GDD/dec)", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color=MUTED)

    for idx, rid in enumerate(ordered_rids):
        y_pos = n_rows - 1 - idx
        rows = by_reg[rid]
        gdds = [r["gdd_c"] for r in rows]
        rains = [r["rain_mm"] for r in rows]
        hds = [float(r["heat_days_gt35"]) for r in rows]
        med_g, sc_g = robust_scale(gdds)
        med_r, sc_r = robust_scale(rains)
        med_h = statistics.median(hds)
        by_yr = {r["year"]: r for r in rows}

        # Row label
        ax.text(-0.18, y_pos + 0.5, rows[0]["name"], ha="right", va="center", fontsize=9.2, fontfamily="serif", color=INK)

        for c, yr in enumerate(years_recent):
            r = by_yr[yr]
            zg = (r["gdd_c"] - med_g) / sc_g
            zr = (r["rain_mm"] - med_r) / sc_r
            tier = classify(zg, zr, r["heat_days_gt35"] - med_h)
            fill, txt_col = TIER_COLORS[tier]
            rect = patches.FancyBboxPatch(
                (c + 0.06, y_pos + 0.08), 0.88, 0.84,
                boxstyle="round,pad=0.02,rounding_size=0.06",
                facecolor=fill, edgecolor=BG, linewidth=0.8,
            )
            ax.add_patch(rect)
            delta = round(r["gdd_c"] - med_g)
            sign = "+" if delta >= 0 else "−"
            ax.text(
                c + 0.5, y_pos + 0.5, f"{sign}{abs(delta)}",
                ha="center", va="center", fontsize=8.1, fontfamily="monospace",
                fontweight="bold" if tier == "extreme" else "normal", color=txt_col,
            )

        # Right-hand slope column with significance indicator
        sl = next(s for s in slopes if s["region"] == rid)
        sig_mark = "" if (sl["significant_at_005_ols"] and sl["significant_at_005_mk"]) else "†"
        col_sl = BURGUNDY if not sig_mark else MUTED
        ax.text(
            n_cols + 0.78, y_pos + 0.5,
            f"+{sl['ols_slope_per_decade']:.1f}{sig_mark}",
            ha="center", va="center", fontsize=8.5, fontfamily="monospace",
            fontweight="bold" if not sig_mark else "normal", color=col_sl,
        )

    # Legend & footnote
    lx = -2.85
    for tier, label in [("cool", "Cool"), ("classic", "Classic"), ("warm", "Warm"), ("extreme", "Extreme")]:
        fill, txt_col = TIER_COLORS[tier]
        rect = patches.FancyBboxPatch(
            (lx, -0.58), 0.34, 0.34,
            boxstyle="round,pad=0.02,rounding_size=0.04",
            facecolor=fill, edgecolor=RULE, linewidth=0.7,
        )
        ax.add_patch(rect)
        ax.text(lx + 0.44, -0.41, label, va="center", ha="left", fontsize=8.6, color=INK)
        lx += 1.55

    ax.text(
        -2.85, -0.96,
        "† Not statistically significant at α = 0.05 under OLS and/or Mann-Kendall (see data/warming_slopes_30yr.csv for 95% CIs & exact p-values). Source: Flavoria / Copernicus ECMWF.",
        fontsize=7.6, color=MUTED, va="center",
    )

    plt.tight_layout(pad=0.6)
    fig.savefig(FIG_DIR / "vintage-matrix.png", dpi=300, facecolor=BG)
    fig.savefig(FIG_DIR / "vintage-matrix.svg", facecolor=BG)
    plt.close(fig)


def plot_burgundy_drift(by_reg: dict[str, list[dict]], slope_by_id: dict[str, dict]) -> None:
    rows = by_reg["bourgogne"]
    sl = slope_by_id["bourgogne"]
    years = [r["year"] for r in rows]
    gdds = [r["gdd_c"] for r in rows]
    rains = [r["rain_mm"] for r in rows]
    hds = [float(r["heat_days_gt35"]) for r in rows]
    med_g, sc_g = robust_scale(gdds)
    med_r, sc_r = robust_scale(rains)
    med_h = statistics.median(hds)

    mx = sum(years) / len(years)
    my = sum(gdds) / len(gdds)
    slope = sl["ols_slope_per_decade"] / 10.0
    intercept = my - slope * mx
    fit_y = [intercept + slope * x for x in years]

    fig, ax = plt.subplots(figsize=(9.2, 4.8), facecolor=BG)
    ax.set_facecolor(PAPER)

    ax.plot(years, gdds, color=SLATE, linewidth=1.6, zorder=2, label="Reanalysed seasonal GDD (ERA5-Land 0.1°)")
    ax.plot(years, fit_y, color=BURGUNDY, linewidth=2.0, linestyle="--", zorder=3,
            label=f"OLS trend: +{sl['ols_slope_per_decade']:.1f} GDD/dec (95% CI [{sl['ols_ci95_low']:+.1f}, {sl['ols_ci95_high']:+.1f}], p={sl['ols_p_value']:.4f})")

    for r in rows:
        zg = (r["gdd_c"] - med_g) / sc_g
        zr = (r["rain_mm"] - med_r) / sc_r
        tier = classify(zg, zr, r["heat_days_gt35"] - med_h)
        fill, _ = TIER_COLORS[tier]
        ax.scatter(r["year"], r["gdd_c"], s=44, facecolor=fill, edgecolor=INK, linewidth=0.9, zorder=4)

    hot = max(rows, key=lambda r: r["gdd_c"])
    cold = min(rows, key=lambda r: r["gdd_c"])
    ax.annotate(f"{hot['year']} ({round(hot['gdd_c']):,})", (hot["year"], hot["gdd_c"]),
                xytext=(0, 9), textcoords="offset points", ha="center", fontsize=8.5,
                fontfamily="monospace", fontweight="bold", color=BURGUNDY)
    ax.annotate(f"{cold['year']} ({round(cold['gdd_c']):,})", (cold["year"], cold["gdd_c"]),
                xytext=(0, -14), textcoords="offset points", ha="center", fontsize=8.5,
                fontfamily="monospace", fontweight="bold", color="#263E47")

    ax.set_title("Burgundy (Beaune / Côte d'Or) Growing-Season Heat Accumulation, 1995–2024",
                 fontsize=12.5, fontweight="bold", fontfamily="serif", color=INK, loc="left", pad=12)
    ax.set_ylabel("Growing Degree Days (°C·days, base 10 °C, Apr–Oct)", fontsize=9.0, color=INK)
    ax.set_xlim(1994.2, 2024.8)
    ax.set_ylim(min(gdds) - 120, max(gdds) + 140)
    ax.grid(axis="y", color=RULE, linewidth=0.7, alpha=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(RULE)
    ax.spines["bottom"].set_color(RULE)
    ax.tick_params(colors=MUTED, labelsize=8.8)
    ax.legend(frameon=True, facecolor=BG, edgecolor=RULE, fontsize=8.2, loc="upper left")

    fig.text(
        0.015, 0.01,
        f"Mann-Kendall p = {sl['mann_kendall_p_value']:.4f} · Theil-Sen = +{sl['theil_sen_slope_per_decade']:.1f} GDD/dec · R² = {sl['r_squared']:.2f} · Source: Copernicus / ECMWF ERA5-Land via CDS.",
        fontsize=7.6, color=MUTED,
    )

    plt.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(FIG_DIR / "burgundy-drift.png", dpi=300, facecolor=BG)
    fig.savefig(FIG_DIR / "burgundy-drift.svg", facecolor=BG)
    plt.close(fig)


def main() -> None:
    by_reg, slopes, slope_by_id = load_all()
    plot_vintage_matrix(by_reg, slopes)
    plot_burgundy_drift(by_reg, slope_by_id)
    print("Generated 300 DPI PNG and vector SVG figures in figures/.")


if __name__ == "__main__":
    main()
