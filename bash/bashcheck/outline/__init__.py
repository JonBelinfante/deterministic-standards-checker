# python-kind: library
"""The outline: a block tree of a Bash file.

It is built with the standard library only. Each name is imported from
the module that defines it.

    from bashcheck.outline.parser import parse
    tree = parse(text)  # raises ParseError, of `pieces`, if the file is
                        # not well formed
"""

from __future__ import annotations

__all__: list[str] = []
