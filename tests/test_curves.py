import pytest

from pwm_patterns.curves import blink, breathe, fade_in, fade_out, loop
from pwm_patterns.gamma import gamma_table


def test_fade_in_is_the_gamma_ramp():
    assert fade_in(8, output_max=255) == gamma_table(8, output_max=255)


def test_linear_fade_in_skips_the_gamma_curve():
    assert fade_in(5, output_max=100, perceptual=False) == [0, 25, 50, 75, 100]


def test_fade_out_is_the_reverse_of_fade_in():
    ramp = fade_in(8, output_max=255)
    down = fade_out(8, output_max=255)
    assert down == list(reversed(ramp))
    assert down[0] == 255
    assert down[-1] == 0


def test_breathe_starts_and_ends_at_the_floor():
    pattern = breathe(9, output_max=255)
    assert pattern[0] == 0
    assert pattern[-1] == 0
    assert max(pattern) == 255


def test_breathe_peaks_in_the_middle():
    pattern = breathe(9, output_max=255)
    assert pattern.index(max(pattern)) == 4


def test_breathe_respects_a_floor():
    pattern = breathe(7, output_max=255, min_duty=20)
    assert pattern[0] == 20
    assert pattern[-1] == 20
    assert min(pattern) >= 20


def test_breathe_is_symmetric():
    pattern = breathe(11, output_max=255)
    assert pattern == list(reversed(pattern))


def test_breathe_needs_at_least_three_steps():
    with pytest.raises(ValueError):
        breathe(2, output_max=255)


def test_blink_is_a_square_wave():
    assert blink(3, 2, output_max=255) == [255, 255, 255, 0, 0]
    assert blink(1, 1, output_max=255, min_duty=10) == [255, 10]


def test_blink_rejects_empty_phases():
    with pytest.raises(ValueError):
        blink(0, 2)
    with pytest.raises(ValueError):
        blink(2, 0)


def test_loop_repeats_the_concatenation():
    first = fade_in(4, output_max=255)
    second = blink(2, 2, output_max=255)
    joined = loop([first, second], repeats=2)
    assert len(joined) == 2 * (len(first) + len(second))
    assert joined[: len(first) + len(second)] == first + second
    assert joined[: len(first)] == first


def test_loop_rejects_bad_input():
    with pytest.raises(ValueError):
        loop([[1, 2]], repeats=0)
    with pytest.raises(ValueError):
        loop([[]], repeats=1)
