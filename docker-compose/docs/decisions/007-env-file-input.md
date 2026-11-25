# 007. The env file is an input for ENV-005 only

Status: **agreed by Jon, 15 November 2026** (`--env-file` required for every file). Revised 15 November 2026 after decision 002.

## Decision

1. `--env-file FILE` is **required** on every `check`. It is the only file the checker reads besides the files it checks. A missing or unreadable env file is exit 2.
2. The checker uses its values only for ENV-005 (a port value must be a whole number from 1 to 65535). A variable with no value in it fails ENV-005.
3. The checker never reads a file named by `env_file:` (SECRET-005).
4. A file that uses `include:` or `extends:` fails STRUCT-006. The checker follows neither (functional requirement F9).
5. The env file is listed among the inputs in the verdict header.

## Why `--env-file` is required, not optional

If optional, a file that uses port variables would pass ENV-005 without the checker running its integer check. That is a pass the checker cannot back up (P1). The cost is one more argument.

## Scope

Required for every file, including components and files with no port variables: one rule for the command line.

Decision 013 (19 November 2026) amends this decision. `--env-file` is optional, and the checker finds the env file beside each file.
