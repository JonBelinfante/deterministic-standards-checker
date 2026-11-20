"""Version 8 clauses (kept in a v2_ file: these rules were rewritten for version 2) (Bash decision 025): a name ending in `_file`, `_path` or `_dir` is a location, not a secret."""
CLAUSES = [
    ("CFG-001", 0, "A literal assigned to a name ending in `_file`, `_path` or `_dir` is a location and is accepted.", "location-names", "literal-password"),
    ("OBS-007", 0, "A log message may expand a name ending in `_file`, `_path` or `_dir`.", "location-names", "secret-in-log"),
    ("SEC-005", 0, "A name ending in `_file`, `_path` or `_dir` may be an argument of an external command.", "location-names", "plain-argument"),
]
