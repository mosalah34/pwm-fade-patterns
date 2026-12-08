"""Print the pattern tables this package generates.

The values are duty counts for a PWM peripheral, not times. How long one step
lasts depends on the timer period in the firmware, which this script does not
know and does not claim anything about.

Run with:  python examples/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pwm_patterns import blink, breathe, fade_in, gamma_table, linear_table, loop, to_c_array
from pwm_patterns.curves import fade_out


def bar(duty, peak, width=32):
    filled = int(round((duty / peak) * width)) if peak else 0
    return "#" * filled


def main():
    print("PWM pattern tables (values are duty counts, not times)")
    print()

    peak8 = 255
    print("Linear vs gamma ramp, 8 steps, 8-bit PWM (0..%d)" % peak8)
    linear = linear_table(8, peak8)
    gamma = gamma_table(8, peak8)
    print("  step  linear  gamma")
    for step, (lin, gam) in enumerate(zip(linear, gamma)):
        print("  %4d  %6d  %5d" % (step, lin, gam))
    print()

    print("Breathing curve, 9 steps, 8-bit PWM")
    print("  step  duty  bar")
    pattern = breathe(9, peak8)
    for step, duty in enumerate(pattern):
        print("  %4d  %4d  %s" % (step, duty, bar(duty, peak8)))
    print()

    print("Blink, 3 steps on then 2 steps off")
    print("  %s" % " ".join(str(v) for v in blink(3, 2, peak8)))
    print()

    show = loop([fade_in(4, peak8), [peak8, peak8], fade_out(4, peak8), [0, 0]])
    print("Looping show: fade in, hold, fade out, off (%d steps)" % len(show))
    print("  %s" % " ".join(str(v) for v in show))
    print()

    print("C array for a 6-step fade at 10-bit resolution (0..1023):")
    print(to_c_array(fade_in(6, 1023), "fade_in_10bit", comment="fade in"))
    print()
    print("Step 0 is always 0 and the last step is always the peak, so a table")
    print("can be walked forward and backward from the same index without a")
    print("special case at either end.")


if __name__ == "__main__":
    main()
