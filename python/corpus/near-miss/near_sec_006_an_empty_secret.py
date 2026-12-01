# python-kind: library
"""A secret that is read from outside."""

__all__ = ["PASSWORD", "TOKEN"]

import os

PASSWORD = os.environ.get("APP_PASSWORD", "")
TOKEN = ""
