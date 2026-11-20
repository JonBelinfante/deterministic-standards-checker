# Bash decision 026: release tools in Python

Status: **agreed by Jon, 20 November 2026.**

## Decision

`tools/release.sh` and `tools/plugin-installer.sh` (and the `tools/runtime.sh` copy they imported) are replaced by `tools/release.py` and `tools/plugin_install.py`, the same tools the Compose flavour has (Compose decision 015). The steps, checks and exit behaviour are the same; `--install-plugin` replaces `INSTALL_PLUGIN=yes`. `make release` and `make plugin-install` run them.

## Why

Two flavours released with different languages and slightly different mechanics. One approach is easier to maintain and to explain. Python is already the language of every other tool in `tools/`, and the release steps are a sequence of `git`, `make` and `gh` calls with checks, which Python does with less ceremony and with real tests of the failure paths.

## Consequences

- The Bash standard no longer applies to these tools (it applies to Bash scripts). Their refusals are tested in `tests/test_release_tools.py` against fakes.
- A machine needs Python 3.9 or later for a release, not Bash 5.0.
- Decisions 019 and 024 are history where they describe the shell tools.
- No change to the checker, the standard or any verdict, so no version change by itself.
