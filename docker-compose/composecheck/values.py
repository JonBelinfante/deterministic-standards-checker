# python-kind: library
"""The env file's values (F-4; decision 007). Read once, as data: `NAME=value` lines. A line with no `=` gives no value,
so the name is absent. Nothing is run or expanded."""

from __future__ import annotations

def parse(raw: bytes) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in raw.decode("utf-8", "replace").split("\n"):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        name, value = stripped.split("=", 1)
        name, value = name.strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        values[name] = value
    return values
