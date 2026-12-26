"""Brewing maths, free of any Home Assistant dependency."""


def abv(original: float | None, final: float | None) -> float | None:
    """Return the estimated alcohol by volume in percent, or None when it cannot be known."""
    if original is None or final is None or not 1 < original <= 1.2 or not 0.9 < final <= original:
        return None
    return round((original - final) * 131.25, 1)
