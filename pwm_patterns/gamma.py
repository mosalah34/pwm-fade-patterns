"""Brightness ramps.

LEDs are not linear: a duty cycle of 50% looks much brighter than half of full
brightness, because perceived brightness follows a power law. Fading a linear
duty ramp therefore looks like it jumps at the bottom and crawls at the top.
Applying the inverse of that power law spreads the visible change evenly over
the steps.
"""

from __future__ import annotations

from typing import List


def _check_levels(levels: int) -> None:
    if levels < 2:
        raise ValueError("levels must be >= 2")


def linear_table(levels: int, output_max: int = 255) -> List[int]:
    """Evenly spaced duty values from 0 to ``output_max``."""
    _check_levels(levels)
    if output_max < 1:
        raise ValueError("output_max must be >= 1")
    step = output_max / (levels - 1)
    return [int(round(i * step)) for i in range(levels)]


def gamma_table(levels: int, output_max: int = 255, gamma: float = 2.2) -> List[int]:
    """Duty values for a perceptually even ramp.

    Step ``i`` maps to ``(i / (levels - 1)) ** gamma * output_max``. The first
    entry is always 0 and the last is always ``output_max``, and the table never
    decreases, so it is safe to walk with an index in both directions.
    """
    _check_levels(levels)
    if output_max < 1:
        raise ValueError("output_max must be >= 1")
    if gamma <= 0.0:
        raise ValueError("gamma must be positive")
    span = float(levels - 1)
    table = []
    for i in range(levels):
        value = int(round(((i / span) ** gamma) * output_max))
        if value < 0:
            value = 0
        elif value > output_max:
            value = output_max
        table.append(value)
    table[0] = 0
    table[-1] = output_max
    return table


def apply_gamma(value: float, output_max: int = 255, gamma: float = 2.2) -> int:
    """Map one normalized value in 0.0..1.0 to a gamma-corrected duty."""
    if output_max < 1:
        raise ValueError("output_max must be >= 1")
    if gamma <= 0.0:
        raise ValueError("gamma must be positive")
    if value < 0.0 or value > 1.0:
        raise ValueError("value must be in 0.0..1.0, got %r" % (value,))
    return int(round((value ** gamma) * output_max))
