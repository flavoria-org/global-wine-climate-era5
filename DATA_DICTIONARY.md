# Data Dictionary — Global Wine Climate, 1995–2024 (v1.1 Dual-Track)

## 1. `data/regions_metadata.csv` (21 rows)

| Column | Type | Description |
| --- | --- | --- |
| `region` | string | Canonical region slug (e.g., `bourgogne`, `mendoza`, `napa`) |
| `climate_anchor_name` | string | Viticultural reference anchor location name |
| `climate_lat`, `climate_lon` | float | WGS84 anchor coordinates (decimal degrees) |
| `temp_lon`, `temp_lat`, `rain_lon`, `rain_lat` | float | CDS grid centres for ERA5-Land temperature and ERA5 precipitation (degrees) |
| `temp_source` | string | Temperature reanalysis source (`ECMWF ERA5-Land`, `models=era5_land`) |
| `temp_resolution_deg` | float | Native spatial resolution of temperature grid (`0.1` deg / ~9 km) |
| `precip_source` | string | Precipitation reanalysis source (`ECMWF ERA5`, `models=era5`) |
| `precip_resolution_deg` | float | Native spatial resolution of precipitation grid (`0.25` deg / ~28 km) |
| `season_months` | string | Growing season window (`Apr-Oct` for NH; `Oct-Apr` for SH) |
| `fetched_at_utc` | ISO-8601 | UTC timestamp of CDS temperature archive retrieval |
| `data_notes` | string | Calibration notes and known physical/orographic limitations |

## 2. `data/growing_seasons_1995_2024.{csv,json}` (630 rows)

| Column | Type | Description |
| --- | --- | --- |
| `region` | string | Canonical region slug |
| `name` | string | English display name |
| `hemisphere` | string | `NH` (Apr–Oct) or `SH` (Oct–Apr indexed by harvest year) |
| `year` | integer | Harvest year (`1995`–`2024`) |
| `gdd_c` | float | Seasonal Growing Degree Days (°C·days, base 10 °C) from ERA5-Land 0.1° |
| `rain_mm` | float | Total growing-season precipitation (mm) from ERA5 0.25° |
| `harvest_rain_mm` | float | Harvest-window precipitation (Sep–Oct NH; Mar–Apr SH, mm) from ERA5 0.25° |
| `heat_days_gt35` | integer | Count of ripening days with `Tmax > 35 °C` (Jul–Sep NH; Jan–Mar SH) from ERA5-Land 0.1° |

## 3. `data/warming_slopes_30yr.{csv,json}` (21 rows)

| Column | Type | Description |
| --- | --- | --- |
| `region` | string | Canonical region slug |
| `ols_slope_per_decade` | float | Ordinary least-squares linear trend in GDD per decade (`10 × slope`) |
| `ols_ci95_low`, `ols_ci95_high` | float | Two-tailed 95% confidence interval bounds for OLS slope (`df = 28`) |
| `ols_p_value` | float | Two-tailed Student-t p-value testing `H0: slope = 0` |
| `theil_sen_slope_per_decade` | float | Non-parametric Theil-Sen median pairwise slope (GDD/decade) |
| `mann_kendall_p_value` | float | Two-tailed Mann-Kendall trend test p-value (tie-corrected) |
| `significant_at_005_ols` | bool | `true` if `ols_p_value < 0.05`, else `false` |
| `significant_at_005_mk` | bool | `true` if `mann_kendall_p_value < 0.05`, else `false` |
| `significance_note` | string | Plain-language statistical interpretation |

## 4. Climate-Style Tier Classification (Used in `figures/vintage-matrix.{png,svg}`)

For each region's 30-season GDD and rain series independently, robust z-scores are computed as `z = (x - median) / (1.4826 * MAD)` (falling back to population std if `1.4826 * MAD <= 1e-6`, then `1`). Evaluated top-down:

- **Extreme**: `z(GDD) >= 1.45` or `<= -1.65`, or `z(Rain) >= 1.85` or `<= -1.75`, or `z(GDD) >= 1.05` with `>= 8` hot days above regional median.
- **Warm**: `z(GDD) >= 0.52`
- **Cool**: `z(GDD) <= -0.52`
- **Classic**: All remaining seasons.
