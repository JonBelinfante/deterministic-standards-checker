# 013. The env file is found beside each file; --env-file overrides it

Status: **agreed by Jon, 19 November 2026.** Amends decision 007 (`--env-file` is no longer required) and decision 010 (where the env file is found). The root stays required (`--root`); the env file must still be inside the root.

## Decision

1. For each checked file, the env file is the first of these that exists in the file's own folder.
   1. `.env`
   2. `default.env`
   If neither exists, the checker checks the file with no values. The port rule then reports each variable that has no value, which is the correct result, not a guess.
2. `--env-file FILE` overrides this for every file in the run. Its path is relative to `--root` and must be inside the root (decision 010), as before. A missing or unreadable override is exit 2.
3. The verdict header lists the env files used, as `envFiles` (a sorted list of root-relative paths; empty when none was used). The text output does not change.

## Why

Most projects keep one `.env` beside the Compose file, so the default should need no argument. `default.env` covers a folder that keeps its values under another name. Finding the file beside the checked file, rather than from the current directory, keeps the output the same wherever the command runs (AC2).

## Consequences

- The checker checks a file that has no env file with no values. Its port references fail with "has no value". So a project that wants the port rule judged must have an env file.
- The checker never reads the env file outside the root.
- Golden samples and the comfort corpus pass their env file explicitly, so their results do not depend on what is beside them.
