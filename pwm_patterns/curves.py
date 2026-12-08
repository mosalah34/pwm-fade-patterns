"""Pattern generators built on the gamma ramps."""

from __future__ import annotations

import math
from typing import Iterable, List, Sequence

from .gamma import gamma_table, linear_table


def fade_in(
    levels: int, output_max: int = 255, gamma: float = 2.2, perceptual: bool = True
) -> List[int]:
    """Ramp from off to full."""
    if perceptual:
        return gamma_table(levels, output_max, gamma)
    return linear_table(levels, output_max)


def fade_out(
    levels: int, output_max: int = 255, gamma: float = 2.2, perceptual: bool = True
) -> List[int]:
    """Ramp from full to off."""
    return list(reversed(fade_in(levels, output_max, gamma, perceptual)))


def breathe(
    levels: int,
    output_max: int = 255,
    gamma: float = 2.2,
    min_duty: int = 0,
    perceptual: bool = True,
) -> List[int]:
    """Half-sine breathe: off, up to full at the middle, back down.

    The sine term is the shape of the perceived brightness; with
    ``perceptual=True`` it is raised to ``gamma`` before scaling, which is the
    inverse of what the eye does, so the visible rise looks smooth.
    """
    if levels < 3:
        raise ValueError("levels must be >= 3")
    if output_max < 1:
        raise ValueError("output_max must be >= 1")
    if min_duty < 0 or min_duty > output_max:
        raise ValueError("min_duty must be inside 0..output_max")
    span = float(levels - 1)
    out = []
    for i in range(levels):
        shape = math.sin(math.pi * i / span)
        if shape < 0.0:
            shape = 0.0
        elif shape > 1.0:
            shape = 1.0
        if perceptual:
            shape = shape ** gamma
        out.append(int(round(min_duty + (output_max - min_duty) * shape)))
    out[0] = min_duty
    out[-1] = min_duty
    return out


def blink(
    on_steps: int,
    off_steps: int,
    output_max: int = 255,
    min_duty: int = 0,
) -> List[int]:
    """Square wave as one period of duty values: on first, then off."""
    if on_steps < 1:
        raise ValueError("on_steps must be >= 1")
    if off_steps < 1:
        raise ValueError("off_steps must be >= 1")
    if output_max < 1:
        raise ValueError("output_max must be >= 1")
    if min_duty < 0 or min_duty > output_max:
        raise ValueError("min_duty must be inside 0..output_max")
    return [output_max] * on_steps + [min_duty] * off_steps


def loop(patterns: Iterable[Sequence[int]], repeats: int = 1) -> List[int]:
    """Concatenate patterns into one long table, repeated ``repeats`` times."""
    if repeats < 1:
        raise ValueError("repeats must be >= 1")
    out: List[int] = []
    for pattern in patterns:
        if not pattern:
            raise ValueError("patterns must not be empty")
        out.extend(int(v) for v in pattern)
    return out * repeats
