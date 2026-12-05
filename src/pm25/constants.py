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

# Physical upper limit for PM2.5 (refined in Task 2 from the data distribution)
PM25_MAX = 1000.0

# Centre of Almaty (for weather)
LAT = 43.238
LON = 76.945

# Chronological split (refined in Task 8 after looking at coverage)
TRAIN_END = "2023-12-31"
VAL_END = "2024-12-31"
