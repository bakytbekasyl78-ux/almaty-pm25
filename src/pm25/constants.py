"""Project-wide constants. Every magic number lives here so it is easy to explain."""

TZ = "Asia/Almaty"          # local time zone for all daily/hourly grouping
SEED = 42                   # fixed random seed (reproducibility)

# WHO 2021 air quality guidelines for PM2.5, micrograms per cubic metre
WHO_ANNUAL = 5.0
WHO_DAILY = 15.0

# Berkeley Earth rule of thumb: ~22 ug/m3 daily average ~ 1 cigarette per day
UG_PER_CIGARETTE_DAY = 22.0

# Months treated as the heating season (to be confirmed with a source)
HEATING_MONTHS = (10, 11, 12, 1, 2, 3)

# A station-day needs at least this many hourly values to get a daily mean
MIN_HOURS_PER_DAY = 18
# A city-day needs at least this many stations
MIN_STATIONS_PER_DAY = 3

# Readings above this are removed. 500 ug/m3 is the top of the US AQI scale; in our data
# almost all values above 500 come from 8 Clarity sensors in summer-autumn 2025 (saturation).
PM25_MAX = 500.0

# A run of this many identical consecutive hourly values is a stuck sensor / filled gap
# (6-decimal values repeated for hundreds of hours in the raw file).
FLATLINE_HOURS = 12

# Centre of Almaty (for weather)
LAT = 43.238
LON = 76.945

# Chronological split (refined in Task 8 after looking at coverage)
TRAIN_END = "2023-12-31"
VAL_END = "2024-12-31"

# Human-readable names of the model features (used in the notebook and on the website)
_WEATHER_LABELS = {
    "w_temp_c": "Temperature", "w_rh": "Humidity", "w_wind_ms": "Wind speed",
    "w_wind_sin": "Wind from east/west", "w_wind_cos": "Wind from north/south",
    "w_precip_mm": "Precipitation", "w_pressure_hpa": "Air pressure",
}
FEATURE_LABELS = {
    "pm25_lag0": "PM2.5 today", "pm25_lag1": "PM2.5 yesterday", "pm25_lag2": "PM2.5 two days ago",
    "pm25_roll7": "PM2.5 average of last 7 days",
    "month_sin": "Time of year (sin)", "month_cos": "Time of year (cos)", "is_heating": "Heating season",
    **{k: f"{v} today" for k, v in _WEATHER_LABELS.items()},
    **{"next_" + k: f"{v} tomorrow" for k, v in _WEATHER_LABELS.items()},
}
