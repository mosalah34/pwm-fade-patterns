"""Emit a pattern table as C source."""

from __future__ import annotations

from typing import Sequence


def to_c_array(values: Sequence[int], name: str, comment: str = "") -> str:
    """Format duty values as a ``static const`` C array.

    The element type follows the largest value: ``uint8_t`` up to 255,
    ``uint16_t`` above that. A 16-bit PWM peripheral is common on MCUs, so the
    table has to be able to hold 0..65535.
    """
    if not values:
        raise ValueError("values must not be empty")
    if not name or not name.replace("_", "").isalnum():
        raise ValueError("name must be a valid C identifier")
    peak = max(int(v) for v in values)
    lowest = min(int(v) for v in values)
    if lowest < 0:
        raise ValueError("duty values must not be negative")
    if peak > 65535:
        raise ValueError("duty values above 65535 do not fit uint16_t")
    ctype = "uint8_t" if peak <= 255 else "uint16_t"

    lines = []
    header = "/* %d steps, peak duty %d */" % (len(values), peak)
    if comment:
        header = "/* %s: %d steps, peak duty %d */" % (comment, len(values), peak)
    lines.append(header)
    lines.append("static const %s %s[%d] = {" % (ctype, name, len(values)))
    row = []
    for value in values:
        row.append("%d," % int(value))
        if len(row) == 12:
            lines.append("    " + " ".join(row))
            row = []
    if row:
        lines.append("    " + " ".join(row))
    lines.append("};")
    return "\n".join(lines)
