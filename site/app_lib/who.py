"""One colour scale for every page, anchored at the WHO 24-hour guideline (15 µg/m³)."""
from pm25.constants import WHO_DAILY

# (upper limit, label, colour). 35 and 55 follow the US EPA PM2.5 breakpoints.
BANDS = [
    (WHO_DAILY, "Within WHO 24-h guideline", "#2e9d5b"),
    (35.0, "Above guideline", "#f2c12e"),
    (55.0, "High", "#f08a24"),
    (150.0, "Very high", "#d7301f"),
    (float("inf"), "Extreme", "#7a0177"),
]


def band(pm25: float) -> tuple[str, str]:
    """(label, colour) of the band a PM2.5 value falls into (upper limits are inclusive)."""
    for upper, label, colour in BANDS:
        if pm25 <= upper:
            return label, colour
    return BANDS[-1][1], BANDS[-1][2]


def color(pm25: float) -> str:
    return band(pm25)[1]


# continuous scale for maps and heatmaps (positions are fractions of 0..150 µg/m³)
SCALE_MAX = 150.0
COLORSCALE = [
    [0.0, "#2e9d5b"], [WHO_DAILY / SCALE_MAX, "#2e9d5b"], [35 / SCALE_MAX, "#f2c12e"],
    [55 / SCALE_MAX, "#f08a24"], [100 / SCALE_MAX, "#d7301f"], [1.0, "#7a0177"],
]
