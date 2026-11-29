# Repository decision 001. CI supply chain: read-only tokens, pinned actions, Dependabot

<!-- toc -->

- [Decision](#decision)
- [Why](#why)
- [What it does not do](#what-it-does-not-do)
- [Consequences](#consequences)

<!-- tocstop -->

Status: **agreed by Jon, 21 November 2026.** This is a decision for the whole repository, not for one flavour (the per-flavour decisions are in `bash/docs/decisions/`, `docker-compose/docs/decisions/` and `docker/docs/decisions/`). It came out of the security review of 21 November 2026.

## Decision

1. **Read-only by default.** Every test workflow declares `permissions: contents: read`. Only the two release workflows (`release.yml`, `docker-compose-release.yml`, and `dockerfile-release.yml` when it exists) declare `contents: write`. They do so because they create a Release.
2. **Third-party actions are pinned to a commit SHA**, with the version in a trailing comment (`actions/checkout@<40 hex> # v4`). A tag can be moved by whoever controls the action's repository; a SHA cannot.
3. **Dependabot keeps the pins current.** `.github/dependabot.yml` checks the GitHub Actions weekly and opens a pull request for each new version. The pull request runs the normal continuous integration (CI). A person reads what changed and merges it. Dependabot never merges by itself.
4. **A new workflow follows the same three rules** from its first commit. A new action is pinned to the SHA of the version chosen, found with `gh api repos/OWNER/REPO/commits/TAG --jq .sha`.

## Why

CI runs code written by other people, and in a release workflow that code can write to the repository. Pinning removes the risk that a moved tag changes what runs. Pinning alone would leave the pins to go stale, so Dependabot is the maintenance. Read-only tokens limit what a compromised test step could do.

## What it does not do

- It does not protect against a malicious update that a person then merges: each Dependabot pull request still needs a look at what changed.
- It covers actions only. The checkers have no runtime dependencies (standard library only), so there is nothing else to update. The one dev dependency set, the pinned validator for the Compose reference run (`jsonschema`, `PyYAML`), is pinned by version in the Makefile. Dependabot does not cover it.
- It does not turn on GitHub's secret scanning or push protection. Those are repository settings that Jon checks on GitHub.

## Consequences

- A workflow edit that adds an action without a SHA is wrong; a reviewer (or a future test) rejects it.
- The first Dependabot run will propose updates for any action that has moved past the pinned SHA.
