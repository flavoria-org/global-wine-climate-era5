# Global wine climate, 1995–2024

[![DOI](https://zenodo.org/badge/github/1511927989.svg)](https://doi.org/10.5281/zenodo.25643482)

How much more growing-season heat does Burgundy receive today? Its fitted trend is **+88.1 growing degree days per decade**. The year-to-year swings are wider than the trend line alone suggests. The 2018 growing season accumulated 1,819 degree days, compared with 1,181 in 1996.

![Burgundy growing-season degree days by vintage, with a fitted linear trend](figures/burgundy-drift.png)

Among the 21 regions in this collection, Provence has the steepest fitted rise (+136.4 degree days per decade) and Maipo Valley the shallowest (+25.1). Each estimate describes one regional grid location over the same 30 harvest years. Individual vineyards can experience different conditions.

| Download | Rows | Contents |
| --- | ---: | --- |
| [Growing seasons · CSV](data/growing_seasons_1995_2024.csv) · [JSON](data/growing_seasons_1995_2024.json) | 630 | One record per region and harvest year |
| [Regional trends · CSV](data/warming_slopes_30yr.csv) · [JSON](data/warming_slopes_30yr.json) | 21 | Ordinary least-squares slope of degree days against year, multiplied by ten |

## Reading a season

Each region is sampled at its reference centroid using the Open-Meteo Historical Weather API with the ECMWF ERA5 model. Each northern season runs April–October. Each southern season runs October–April and takes the year in which April falls. The summaries span 4,410 region-months.

| Column | Meaning |
| --- | --- |
| region, name, hemisphere, year | Region identifier, English name, NH or SH, harvest year |
| gdd_c | Seasonal sum of daily growing degree days in °C·days. Each day contributes the positive part of (daily maximum + minimum temperature)/2 − 10 °C. |
| rain_mm | Total growing-season precipitation in mm |
| harvest_rain_mm | Precipitation in September–October (NH) or March–April (SH), in mm |
| heat_days_gt35 | Count of days with maximum temperature strictly above 35 °C in July–September (NH) or January–March (SH) |

Run `python scripts/reproduce.py` with Python 3.10 or later to regenerate the two trend files from the seasonal CSV. The slopes are descriptive estimates based on the published one-decimal seasonal GDD values.

## Ten vintages in context

![Matrix of 21 regions by ten harvest years, 2015–2024](figures/vintage-matrix.png)

Read across a row to compare each vintage with that region's 1995–2024 history. The numbers in the cells are GDD departures from its median. The four colours describe climate style. A cool or very wet season can share the extreme category with a hot one.

For GDD and rain independently, subtract the region's 30-season median and divide by 1.4826 times its median absolute deviation. If that scale is at most 0.000001, use the population standard deviation, then 1 if that also falls below or equals the threshold.

| Style | Rule, evaluated from the top |
| --- | --- |
| Extreme | GDD standardized departure ≥ 1.45 or ≤ −1.65, rain departure ≥ 1.85 or ≤ −1.75, or GDD departure ≥ 1.05 with at least eight hot days above the regional median hot-day count |
| Warm | GDD departure ≥ 0.52 |
| Cool | GDD departure ≤ −0.52 |
| Classic | All remaining seasons |

Select a cell for its climate brief in the [interactive vintage matrix](https://flavoria.org/en/tools/vintage-matrix/), or look up a region and year in [Quick Lookup](https://flavoria.org/en/tools/quick-lookup/). For the viticultural context, read [Same grape, different climate](https://flavoria.org/en/research/same-grape-different-climate/) and [Appellation classifications](https://flavoria.org/en/research/appellation-classifications/).

## Citation and sources

Flavoria (2026). *Global wine climate, 1995–2024* (v1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25643483 (all versions: https://doi.org/10.5281/zenodo.25643482). Seasonal aggregation, regional trends and figures by [Flavoria](https://flavoria.org/). Contains modified Copernicus Climate Change Service information, delivered via [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api). Neither the European Commission nor ECMWF is responsible for use of these derived data. The dataset and figures are distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain the source credits and identify any changes when reusing them.
