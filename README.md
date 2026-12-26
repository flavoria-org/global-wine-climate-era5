# Global wine climate, 1995–2024 (v1.1 Dual-Track Release)

[![DOI](https://zenodo.org/badge/github/1511927989.svg)](https://doi.org/10.5281/zenodo.25643482)

At the Burgundy reference grid point, the fitted seasonal heat trend is **+124.0 GDD per decade** (95% CI [+54.1, +193.9]). The analysis covers thirty harvests from 1995 to 2024.

![Burgundy growing-season degree days by vintage, with a fitted linear trend](figures/burgundy-drift.png)

The largest fitted increase was in Rhône Valley (+138.9 GDD per decade). The smallest was in Maipo Valley (+41.1 GDD per decade).

| Download | Rows | Contents |
| --- | ---: | --- |
| [Region anchors & metadata · CSV](data/regions_metadata.csv) | 21 | Calibrated viticultural climate anchors, grid centres, dual-track sources & caveats |
| [Growing seasons · CSV](data/growing_seasons_1995_2024.csv) · [JSON](data/growing_seasons_1995_2024.json) | 630 | One record per region and harvest year (1995–2024) |
| [Regional trends & significance · CSV](data/warming_slopes_30yr.csv) · [JSON](data/warming_slopes_30yr.json) | 21 | OLS slope/decade, 95% CI, OLS p-value, Theil-Sen slope, and Mann-Kendall p-value |

## Explicit Dual-Track Architecture & Resolution

We downloaded hourly point records directly from the Copernicus Climate Data Store. The metadata file lists the two actual grid centres for every reference location.

- **Temperature** from [ERA5-Land](https://doi.org/10.24381/ee82e357) at 0.1°. Daily extrema are computed from the 24 hourly 2 m temperatures in UTC, converted from kelvin. No local elevation adjustment is applied.
- **Precipitation** from [ERA5](https://doi.org/10.24381/1cf1ad76) at 0.25°. We sum one-hour amounts ending at 01:00 through the following 00:00 UTC, then convert metres to millimetres.

Each Northern Hemisphere season runs **April–October** (1995–2024). Each Southern Hemisphere season runs **October–April** (1994/95–2023/24) and is indexed by the calendar year in which April falls.

### Known Physical Limitations

- **Andean rainfall**. October–April totals exceed gauge averages over matched complete seasons at [Mendoza Aero, WMO 87418](https://ds.data.jma.go.jp/tcc/tcc/products/climate/climatview/graph_mkhtml.php?d=0&e=0&k=1&m=4&n=87418&p=999&s=3&y=2024) and [Quinta Normal, DMC 330020](https://climatologia.meteochile.gob.cl/application/historico/aguaCaidaHistoricaMensual/330020). A point gauge and a cell cover different terrain. These are regional comparisons, not correction factors.
- **Napa and Sonoma**. Unresolved marine fog can affect estimated heat accumulation.
- **Single-point reference vs. parcel microclimate**: Each anchor represents one viticultural grid cell; individual slopes, frost pockets, and hail corridors vary.

## Statistical Significance & Interpretation

With a 30-season sample (`n = 30`), interannual meteorological variance strongly influences single-threshold hypothesis tests. All regional trends should be interpreted jointly through **point estimates, 95% confidence intervals, and non-parametric Mann-Kendall / Theil-Sen robustness**, rather than as binary pass/fail verdicts:

- 20 of 21 positive slopes meet the 0.05 threshold in both tests. These are per-region tests without a multiple-testing adjustment.


## Reproducing the Data & Figures

All scripts require Python 3.10+ (figure generation additionally requires `matplotlib`):

```bash
# 1. Optional independent verification with cdsapi and an authorised CDS account
python scripts/fetch_and_aggregate.py

# 2. Recompute 21-region OLS (95% CI, p) + Theil-Sen + Mann-Kendall trend tables (stdlib only)
python scripts/reproduce.py

# 3. Regenerate 300 DPI PNG and vector SVG publication figures
python scripts/plot_figures.py
```

## Ten vintages in context

![Matrix of 21 regions by ten harvest years, 2015–2024](figures/vintage-matrix.png)

Read across a row to compare each vintage with that region's 1995–2024 median. Cell values show GDD departures (°C·days); colors encode deterministic climate-style tiers based on robust MAD z-scores (see `DATA_DICTIONARY.md`). Vector SVG editions are published alongside PNGs in `figures/`.

Explore the interactive tools at [Flavoria Vintage Matrix](https://flavoria.org/en/tools/vintage-matrix/) and [Quick Lookup](https://flavoria.org/en/tools/quick-lookup/).

## Citation and sources

See [`CITATION.cff`](CITATION.cff) for machine-readable metadata.

Flavoria (2026). *Global wine climate, 1995–2024* (v1.1.0 Dual-Track Revision) [Data set]. Zenodo Concept DOI: https://doi.org/10.5281/zenodo.25643482. Contains modified Copernicus Climate Change Service information (ECMWF ERA5-Land & ERA5), downloaded from the Climate Data Store and aggregated by Flavoria. Neither the European Commission nor ECMWF is responsible for use of these derived data. Distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
