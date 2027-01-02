"""Offline validation only. Never calibrate on test predictions."""

from math import exp, isfinite, log1p
from statistics import fmean


def probability(logit, temperature):
    if not isfinite(logit) or not isfinite(temperature) or temperature <= 0:
        raise ValueError("Invalid score or temperature")
    z = logit / temperature
    tail = exp(-abs(z))
    return 1 / (1 + tail) if z >= 0 else tail / (1 + tail)


def calibrate(calibration, validation):
    """Mappings of independent group IDs to (binary target, logit) lists."""
    if set(calibration).intersection(validation):
        raise ValueError("Group overlap")

    def unpack(groups):
        rows = [row for group in groups.values() for row in group]
        if {y for y, _ in rows} != {0, 1} or any(not isfinite(x) for _, x in rows):
            raise ValueError("Both labels and finite scores required")
        return rows

    fit = unpack(calibration)
    check = unpack(validation)

    def nll(t):
        return fmean(
            max(x / t, 0) - y * x / t + log1p(exp(-abs(x / t))) for y, x in fit
        )

    best = min((1.0, 0.5, 0.75, 1.25, 1.5, 2.0, 3.0, 4.0), key=nll)

    def brier(t):
        return fmean((probability(x, t) - y) ** 2 for y, x in check)

    return dict(
        temperature=best, validation_before=brier(1.0), validation_after=brier(best)
    )


def decision(p, low, high):
    if not 0 <= p <= 1 or not 0 < low < high < 1:
        raise ValueError("Invalid probability or abstention interval")
    if p >= high:
        return "pothole"
    if p <= low:
        return "no_visible_pothole"
    return "abstain"
