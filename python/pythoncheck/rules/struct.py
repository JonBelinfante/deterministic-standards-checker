# python-kind: library
"""The structure rules (STRUCT): whether the file parses and how it opens."""

from pythoncheck.rules import base
from pythoncheck.sources import Source
from pythoncheck.syntax import errors

__all__ = ["DeclaresItsProfile", "NoNewerSyntax", "Parses", "RULES"]


class Parses(base.Rule):
    """STRUCT-001: the file parses as Python 3.12.

    It is not applicable to bytes that are not text, which LAY-001 judges,
    or to a file with a newer form, which STRUCT-002 judges.
    """

    id = "PYT-STRUCT-001"

    def check_source(self, source: Source) -> base.Outcome:
        """Report the one fault that stopped the file from being read."""
        parsed = source.parsed
        if not parsed.decoded.valid or parsed.newer:
            return base.Outcome()
        if parsed.error is None:
            return base.Outcome(True)
        error = parsed.error
        found = base.Finding(error.line, error.column + 1,
                             errors.describe(error))
        return base.Outcome(True, (found,))


class NoNewerSyntax(base.Rule):
    """STRUCT-002: no syntax newer than Python 3.12.

    The three forms are found from the tokens, so the answer is the same on
    every interpreter (Python decision 005).
    """

    id = "PYT-STRUCT-002"

    def check_source(self, source: Source) -> base.Outcome:
        """Report each type-parameter default, template string and
        `except A, B:` that the file uses."""
        parsed = source.parsed
        if not parsed.decoded.valid:
            return base.Outcome()
        found = tuple(
            base.Finding(
                form.line, form.column + 1, f"{form.form} is newer than 3.12"
            )
            for form in parsed.newer
        )
        return base.Outcome(True, found)


class DeclaresItsProfile(base.Rule):
    """STRUCT-009: the first line, or the second after a shebang, declares
    the profile."""

    id = "PYT-STRUCT-009"

    def check_source(self, source: Source) -> base.Outcome:
        """Report a file that has no valid `# python-kind:` line."""
        if source.profile is not None:
            return base.Outcome(True)
        found = base.Finding(
            1, 1,
            "no `# python-kind:` line of script, library or test on the "
            "first line, or on the second after a shebang",
        )
        return base.Outcome(True, (found,))


RULES = (Parses, NoNewerSyntax, DeclaresItsProfile)
