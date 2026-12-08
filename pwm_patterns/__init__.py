"""Gamma-corrected fade, breathing and blink tables for PWM outputs.

Pure Python, no dependencies. The tables are plain integer duty values, so the
same numbers can be dropped into firmware as a constant array.
"""

from .curves import blink, breathe, fade_in, fade_out, loop
from .export import to_c_array
from .gamma import apply_gamma, gamma_table, linear_table

__all__ = [
    "gamma_table",
    "linear_table",
    "apply_gamma",
    "fade_in",
    "fade_out",
    "breathe",
    "blink",
    "loop",
    "to_c_array",
]

__version__ = "0.1.0"
