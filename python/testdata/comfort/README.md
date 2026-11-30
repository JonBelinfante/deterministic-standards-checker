# Comfort reference files

Four whole files that a person would write, one for each profile and one larger library. Each must pass every rule that applies to its profile (PRD AC13). They are written from the standard and checked by `tests/test_comfort.py` (task A-1). A rule that fails one is either a defect in the file or a proposal to change the rule, which needs Jon's approval.

| File | Profile | What it shows |
|---|---|---|
| `line_report.py` | script | Entry point, usage message, logging set up in `main`, exit codes. |
| `text_stats.py` | library | `__all__`, a data class, a compiled pattern, defaults. |
| `inventory.py` | library | A larger library: an enum, an error type, a class, a file in and out. |
| `test_text_stats.py` | test | Tests that name the exception and the message they expect. |
