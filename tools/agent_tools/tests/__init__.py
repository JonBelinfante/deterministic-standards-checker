# python-kind: library
"""Tests of the agent tools."""

from __future__ import annotations

__all__: list[str] = []

import os

# Every test of a tool runs with the event log off, so that no test
# writes to the build's own log.
EVENTS_OFF = os.environ.setdefault("AGENT_EVENTS_OFF", "1")
