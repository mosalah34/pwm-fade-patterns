# pwm-fade-patterns

Gamma-corrected fade, breathing and blink tables for PWM outputs, in pure Python.

Fading an LED with a linear duty ramp looks wrong: the first few steps look like
a jump, and the top of the ramp looks like it barely changes. Perceived
brightness follows a power law, so the ramp has to be shaped by the inverse of
that power law. This package builds those ramps and the common patterns on top
of them, and prints them as C arrays you can paste into firmware.

The output is plain integer duty counts. Nothing here talks to a timer, so there
is no dependency and nothing to mock in a test.

## What is in the box

| Module | Purpose |
| --- | --- |
| `pwm_patterns/gamma.py` | linear and gamma-corrected ramps, single-value gamma mapping |
| `pwm_patterns/curves.py` | fade in, fade out, breathe, blink, loop |
| `pwm_patterns/export.py` | format a table as a `static const` C array |

## Quick start

```python
from pwm_patterns import gamma_table, breathe, to_c_array

ramp = gamma_table(16, output_max=255)      # 16 perceptual steps, 8-bit PWM
print(ramp)

pattern = breathe(9, output_max=255, min_duty=0)   # off, up, back down
print(pattern)

print(to_c_array(ramp, "fade_in", comment="fade in"))
```

## How the ramp is built

Step `i` of `levels` maps to:

```
duty = round( (i / (levels - 1)) ** gamma * output_max )
```

with `gamma` defaulting to 2.2, the usual rough figure for an LED. The first
entry is forced to 0 and the last to `output_max`, so a table can be walked
forward and backward from one index with no special case at either end, and the
table never decreases.

`breathe()` uses a half sine for the shape, then raises it to `gamma` before
scaling when `perceptual=True`. That makes the visible rise look even, rather
than the duty value.

## Example output

`python examples/demo.py` prints the tables:

```
PWM pattern tables (values are duty counts, not times)

Linear vs gamma ramp, 8 steps, 8-bit PWM (0..255)
  step  linear  gamma
     0       0      0
     1      36      4
     2      73     16
     3     109     40
     4     146     74
     5     182    122
     6     219    182
     7     255    255

Breathing curve, 9 steps, 8-bit PWM
  step  duty  bar
     0     0  
     1    31  ####
     2   119  ###############
     3   214  ###########################
     4   255  ################################
     5   214  ###########################
     6   119  ###############
     7    31  ####
     8     0  

Blink, 3 steps on then 2 steps off
  255 255 255 0 0

Looping show: fade in, hold, fade out, off (12 steps)
  0 23 105 255 255 255 255 105 23 0 0 0

C array for a 6-step fade at 10-bit resolution (0..1023):
/* fade in: 6 steps, peak duty 1023 */
static const uint16_t fade_in_10bit[6] = {
    0, 30, 136, 333, 626, 1023,
};

Step 0 is always 0 and the last step is always the peak, so a table
can be walked forward and backward from the same index without a
special case at either end.
```

The output is deterministic: no randomness, no clock, no floating point in the
printed values.

## Tests

```
python -m pytest -q
```

The suite covers ramp endpoints and monotonicity, the gamma-1 identity, the
effect of a larger gamma, argument validation, the breathe peak and symmetry, the
blink square wave, loop concatenation, and the C array element type and row
wrapping.

## Notes and limits

- One global gamma value per table. Real LEDs differ, and a strip with mixed
  bins needs per-channel correction; this package does not model that.
- The gamma figure is a perceptual approximation, not a calibrated correction
  curve for a specific part.
- `to_c_array` emits `uint8_t` up to a peak of 255 and `uint16_t` above that. It
  does not emit the peripheral setup, the timer period, or the ISR that walks
  the table.
- Step timing is left to the firmware. Nothing here has been run on hardware,
  and no claims are made about refresh rates, flicker or power.
- The demo runs in CPython on a laptop.

## Layout

```
pwm_patterns/        package
tests/               pytest suite
examples/demo.py     prints the tables above
```
