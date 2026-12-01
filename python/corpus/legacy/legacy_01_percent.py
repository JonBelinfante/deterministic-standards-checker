# python-kind: library
"""Greet people."""

__all__ = ["greet", "describe"]


def greet(name):
    """Greet a person."""
    return "Hello, %s!" % name


def describe(name, age):
    """Describe a person."""
    return "{} is {} years old".format(name, age)
