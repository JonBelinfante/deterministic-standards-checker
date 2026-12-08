# Repository decision 008. black, pinned by hash, for the tests of the Python fixers

Status: **agreed by Jon, 8 December 2026.** It adds to [Repository decision 001](001-ci-supply-chain.md), which covers actions and stays as written.

## Decision

1. Two of the tools in `python/tools/fixer/` (`pyfix fix`, `strsplit`) run the formatter black. The Python test and release workflows install it so that the tests run the real formatter.
2. black 25.1.0 and its five dependencies are pinned by version and SHA-256 in `python/tools/fixer/requirements.txt`, installed with `--require-hashes --only-binary :all:`.
3. Line and branch coverage of `tools/fixer` at 100 per cent is part of the Python release gate (`make py-release`, `python-release.yml`).

## Why

A stand-in formatter would leave the real behaviour untested. Hashes mean that a changed file on the package index cannot run in CI.

## What it does not do

- The checker gains no dependency. black is not in the single file or the plugin.
- Dependabot does not cover this list. An update is made by hand.
