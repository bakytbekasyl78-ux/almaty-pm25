# Data notes (Task 1)

Source: Kaggle `fichka/almaty-air-quality-history` (MIT), downloaded 2026-12-05 into `data/raw/`.
Weather: Open-Meteo archive API (`/v1/archive`, `timezone=Asia/Almaty`, `wind_speed_unit=ms`), saved by `scripts/fetch_weather.py`.

## Files
| File | Rows | Notes |
|---|---|---|
| `air_quality_data.csv` | 544 943 | hourly, `datetime` in UTC, 2020-04-09 16:00 to 2026-01-07 19:00 |
| `locations_air_gradient.csv` | 107 | station metadata, `provider_name == AirGradient` |
| `locations_else.csv` | 39 | metadata for AirNow (1) and Clarity (38) stations |
| `weather_almaty.csv` | 50 663 | hourly local time, no missing values; 2024-03-01 has 23 hours (UTC+6 to UTC+5 switch) |

## Raw columns -> canonical names
`datetime`->`ts`, `location_id`->`station_id`, `pm25`, `pm1`, `pm10`, `relativehumidity`->`rh`, `temperature`->`temp_c`, `um003` (ignored), `name`, `lat`, `lon`, `provider_name`->`source`.
Location files have `locality`, `first_utc`, `last_utc` but **no district field**, so Q2 uses stations and a coordinate grid, not districts.

## Findings that shape the design
1. **Spatial coverage starts in 2024.** Stations per year: 2020-2023: 1, 2024: 40, 2025: 142, 2026: 104 (to 7 Jan).
2. **One long reference station:** AirNow id 8876 ("Almaty", US consulate) has ~hourly data 2020-04-09 to 2025-11-14 (49 076 rows, median 15.5, mean about 25-40 per year). Clarity: 38 stations, 2024-04-24 to 2025-12-01. AirGradient: 107 stations, 2024-11-08 to 2026-01-07, many short-lived (only 39 stations have >= 60 days of hourly values).
3. **Provider shares of rows:** Clarity 447 k (82%), AirNow 49 k, AirGradient 49 k.
4. **Provider levels differ a lot:** PM2.5 median AirGradient 53.7, AirNow 15.5, Clarity 14.5 (low-cost sensors in residential areas vs a reference-grade monitor; must be discussed, not hidden).
5. **Missingness:** pm25 2.6% empty; pm1, pm10, temperature, humidity about 91-98% empty (only AirGradient has them). So the `pm25 > pm10` check applies to a small subset.
6. **Outliers:** no negative values and no duplicates; but 9 781 Clarity values above 500 (99th percentile 758, max 999.4); four Clarity stations (2812649, 2812691, 2812716, 2812753) produce nearly all values above 900 (saturation-like). Many Clarity values are exactly 0.0 (16 519 rounded zeros), to be checked as sensor errors.
7. Time zone: Asia/Almaty was UTC+6 until 2024-03-01 and UTC+5 after; the weather response confirms it (+06:00 to +05:00).

## Consequences for the plan
- City-wide multi-station analysis (map, Q2) uses 2024-04 and later.
- Long-term analysis (years, seasons, Q1) and the forecast model use the **AirNow reference station** (2020-2025), where a 4+ year training window exists. Multi-station city mean is used only from 2024 on and as a secondary series.
- Thresholds (final values in `constants.py`, justification in Task 2 below once the cleaning is done).
