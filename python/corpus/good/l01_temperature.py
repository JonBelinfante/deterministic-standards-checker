# python-kind: library
"""Convert between temperature scales."""

__all__ = ["Scale", "convert"]

from enum import Enum

ABSOLUTE_ZERO_CELSIUS = -273.15
FAHRENHEIT_OFFSET = 32.0
FAHRENHEIT_RATIO = 1.8


class Scale(Enum):
    """A temperature scale."""

    CELSIUS = "celsius"
    FAHRENHEIT = "fahrenheit"
    KELVIN = "kelvin"


def to_celsius(value: float, scale: Scale) -> float:
    """Turn a temperature into degrees Celsius.

    Args:
        value: The temperature.
        scale: The scale that the temperature is in.

    Returns:
        The temperature in degrees Celsius.
    """
    if scale is Scale.FAHRENHEIT:
        return (value - FAHRENHEIT_OFFSET) / FAHRENHEIT_RATIO
    if scale is Scale.KELVIN:
        return value + ABSOLUTE_ZERO_CELSIUS
    return value


def convert(value: float, source: Scale, target: Scale) -> float:
    """Convert a temperature from one scale to another.

    Args:
        value: The temperature.
        source: The scale that it is in.
        target: The scale to give.

    Returns:
        The temperature in the target scale.

    Raises:
        ValueError: The temperature is below absolute zero.
    """
    celsius = to_celsius(value, source)
    if celsius < ABSOLUTE_ZERO_CELSIUS:
        raise ValueError("below absolute zero")
    if target is Scale.FAHRENHEIT:
        return celsius * FAHRENHEIT_RATIO + FAHRENHEIT_OFFSET
    if target is Scale.KELVIN:
        return celsius - ABSOLUTE_ZERO_CELSIUS
    return celsius
