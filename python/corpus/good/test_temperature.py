# python-kind: test
from l01_temperature import Scale, convert
import pytest


def test_water_freezes_at_zero_celsius():
    assert convert(32.0, Scale.FAHRENHEIT, Scale.CELSIUS) == 0.0


def test_water_boils_at_one_hundred_celsius():
    assert convert(100.0, Scale.CELSIUS, Scale.FAHRENHEIT) == 212.0


def test_kelvin_starts_at_absolute_zero():
    assert convert(0.0, Scale.KELVIN, Scale.CELSIUS) == pytest.approx(-273.15)


def test_below_absolute_zero_is_refused():
    with pytest.raises(ValueError, match="below absolute zero"):
        convert(-1.0, Scale.KELVIN, Scale.CELSIUS)
