"""Version 8 clauses for SEC-008 (Bash decision 025): a secret is not written to a file before `umask 077`."""
CLAUSES = [
    ("SEC-008", 0, "A secret written to a file after `umask 077` is accepted.", "after-umask", "no-umask"),
    ("SEC-008", 0, "A secret written to a file with no earlier `umask` is reported.", "after-umask", "no-umask"),
    ("SEC-008", 0, "An `umask` that comes later does not count.", "after-umask", "umask-after"),
    ("SEC-008", 0, "A mask that leaves group or other bits open does not count.", "after-umask", "weak-umask"),
    ("SEC-008", 0, "A name that is not secret-like is not covered.", "no-secret", "no-umask"),
    ("SEC-008", 0, "A name ending `_file`, `_path` or `_dir` is a location and is not covered.", "location-name", "no-umask"),
    ("SEC-008", 0, "A command that writes no file (a pipe) is not covered.", "not-a-file", "no-umask"),
    ("SEC-008", 0, "The length `${#name}` is not the secret.", "length-only", "no-umask"),
]
