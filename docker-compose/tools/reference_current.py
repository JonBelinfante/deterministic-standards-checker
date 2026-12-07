#!/usr/bin/env python3
# python-kind: script
"""Say whether the recorded official results are current.

Usage:
    python3 -B -m tools.reference_current

The recorded results state a digest of their inputs, the schema and
the invalid files. This tool compares it with the inputs now, using
the standard library only. The same inputs and the pinned packages give
the same results, so a rerun of tools.reference_run is needed only when
the digest differs, and `make py-reference` reruns only then.

Exit codes:
    0  the recorded results match the schema and the invalid files.
    1  the recorded results are out of date.
"""

from __future__ import annotations

import sys

from tools import reference_digest

EXIT_OK = 0
EXIT_OUT_OF_DATE = 1


def main() -> int:
    """Compare the recorded digest with the inputs now.

    Returns:
        The exit code.
    """
    recorded = reference_digest.recorded_inputs_sha256()
    if recorded == reference_digest.inputs_sha256():
        print("the recorded official results match the schema and the "
              "invalid files")
        return EXIT_OK
    print("the recorded official results are out of date: the schema or "
          "an invalid file changed")
    return EXIT_OUT_OF_DATE


if __name__ == "__main__":
    sys.exit(main())
