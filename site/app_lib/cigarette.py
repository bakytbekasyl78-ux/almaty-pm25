"""Berkeley Earth rule of thumb: breathing ~22 µg/m³ of PM2.5 for a day ~ smoking one cigarette."""
from pm25.constants import UG_PER_CIGARETTE_DAY

SOURCE_URL = "https://berkeleyearth.org/air-pollution-and-cigarette-equivalence"


def equivalent(pm25_daily: float) -> float:
    """Cigarettes per day roughly equivalent to a daily mean PM2.5 (a rough, non-medical estimate)."""
    return pm25_daily / UG_PER_CIGARETTE_DAY
