import pytest

from pwm_patterns.export import to_c_array


def test_eight_bit_peak_uses_uint8_t():
    text = to_c_array([0, 10, 255], "fade", comment="fade in")
    assert "static const uint8_t fade[3]" in text
    assert "0, 10, 255," in text
    assert "fade in" in text


def test_sixteen_bit_peak_uses_uint16_t():
    text = to_c_array([0, 512, 1023], "fade16")
    assert "static const uint16_t fade16[3]" in text
    assert "1023," in text


def test_long_tables_wrap_at_twelve_values_per_row():
    text = to_c_array(list(range(26)), "long_table")
    body = [line for line in text.splitlines() if line.startswith("    ")]
    assert len(body) == 3
    assert body[0].count(",") == 12
    assert body[-1].strip() == "24, 25,"


def test_empty_table_is_rejected():
    with pytest.raises(ValueError):
        to_c_array([], "fade")


def test_negative_values_are_rejected():
    with pytest.raises(ValueError):
        to_c_array([0, -1], "fade")


def test_values_above_uint16_are_rejected():
    with pytest.raises(ValueError):
        to_c_array([0, 70000], "fade")


def test_bad_identifier_is_rejected():
    with pytest.raises(ValueError):
        to_c_array([0, 1], "fade table")
