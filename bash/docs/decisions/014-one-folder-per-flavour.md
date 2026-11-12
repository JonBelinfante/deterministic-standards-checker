# 014: One folder per flavour

Date: 11 November 2026. Decided by Jon Belinfante before the first commit.

## Decision

The product is a checker for Bash, Docker, Python and Java, and only Bash is built. Everything specific to a flavour (implementation, tests, test data, the standard, design notes, decisions, changelog, Makefile) lives in that flavour's folder, `bash/` for now. Shared material stays at the top: `docs/` (the PRD, product brief, proposal, constitution), `CLAUDE.md`, `README.md` and `.github/`.

Retired material is deleted, not kept in the tree.

Every command is run from the flavour folder (`cd bash && make py-test`). CI runs with `working-directory: bash`.

## Why

A second flavour should not have to share, or be confused by, the first one's tests and data. Moving the first now, while it is the only one, costs one move; moving it later costs a move plus a clean-up of anything that grew to depend on the shared root.

## Check

After the move: 1,042 tests pass from `bash/`, `make py-run` conforms, and no relative link in a document is broken. The single-file build gives the same checksum as before the move (it contains only the package).
