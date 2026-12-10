# python-kind: library
"""Names and versions that appear in every verdict (PRD F8, AC10)."""

__all__ = ["NAME", "PARSER_NAME", "PARSER_VERSION", "VERSION"]

NAME = "bash-check"
VERSION = "1.2.0"

# The parser is part of the checker (PRD section 10), so it is versioned
# with it.
PARSER_NAME = "bashcheck.outline"
PARSER_VERSION = "1"
