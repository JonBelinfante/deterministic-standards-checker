# python-kind: library
"""A long pattern in verbose form."""

__all__ = ["DATE"]

import re

DATE = re.compile(
    r"""
    (?P<year>\d{4})   # four digits
    -(?P<month>\d{2}) # two digits
    -(?P<day>\d{2})   # two digits
    """,
    re.VERBOSE,
)
