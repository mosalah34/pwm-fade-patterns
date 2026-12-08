import pytest

from pwm_patterns.gamma import apply_gamma, gamma_table, linear_table


def test_ramp_starts_at_zero_and_ends_at_full():
    table = gamma_table(16, output_max=255)
    assert table[0] == 0
    assert table[-1] == 255
    assert len(table) == 16


def test_ramp_never_decreases():
    for levels in (2, 3, 8, 64):
        table = gamma_table(levels, output_max=255)
        for earlier, later in zip(table, table[1:]):
            assert later >= earlier


def test_two_steps_is_off_and_on():
    assert gamma_table(2, output_max=255) == [0, 255]


def test_gamma_one_matches_the_linear_ramp():
    assert gamma_table(9, output_max=100, gamma=1.0) == linear_table(9, output_max=100)


def test_gamma_darkens_the_middle_of_the_ramp():
    gamma = gamma_table(9, output_max=255)
    linear = linear_table(9, output_max=255)
    assert gamma[4] < linear[4]
    assert gamma[4] > 0


def test_higher_gamma_pushes_more_steps_to_the_bottom():
    soft = gamma_table(16, output_max=255, gamma=1.5)
    strong = gamma_table(16, output_max=255, gamma=2.8)
    assert strong[8] < soft[8]


def test_output_max_is_respected():
    table = gamma_table(8, output_max=1023)
    assert max(table) == 1023
    assert all(0 <= v <= 1023 for v in table)


def test_apply_gamma_maps_the_ends_exactly():
    assert apply_gamma(0.0, 255) == 0
    assert apply_gamma(1.0, 255) == 255
    assert 0 < apply_gamma(0.5, 255) < 128


def test_bad_arguments_are_rejected():
    with pytest.raises(ValueError):
        gamma_table(1, output_max=255)
    with pytest.raises(ValueError):
        gamma_table(8, output_max=0)
    with pytest.raises(ValueError):
        gamma_table(8, output_max=255, gamma=0.0)
    with pytest.raises(ValueError):
        linear_table(1)
    with pytest.raises(ValueError):
        apply_gamma(1.5, 255)
    with pytest.raises(ValueError):
        apply_gamma(0.5, 255, gamma=-1.0)
