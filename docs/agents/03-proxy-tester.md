# 3. Proxy tester

Part of [the agent design](README.md). Status: built, as [.claude/agents/proxy-tester.md](../../.claude/agents/proxy-tester.md), with the hook policy `proxy-tester`. Its fence is tested; it has not done real work yet.

## Purpose

Find out, before any checker exists, whether a draft rule would flag acceptable code, by running a rough version of it over real files and reading what it finds.

## When it runs

During the standard phase, in rounds with the drafter, on the rules the drafter marks.

## Responsibilities

- Write a throwaway detector for each marked rule, in a research file outside the checker, as `python/corpus/proxy_audit.py` was.
- Run the detectors with `proxy_run` over a pinned list of real files, with a fixed seed for the sample of hits.
- Read every sampled hit, and classify each as a true finding or acceptable code.
- Recommend for each rule: keep, narrow (and how) or drop, with the evidence. Use the form of `python/docs/design/python-standard-proxy-test.md`.
- State what the test does not prove: rules with no hits, and sets of files that are missing.

## Not its responsibility

Deciding a rule's fate (the drafter recommends, Jon decides); writing checker code (detectors are never reused).

## Inputs

The candidate rules marked for testing; the proxy set from `<flavour>/docs/design/real-files.json`, with its checksums; the seed. Never the held-back set.

## Outputs

The detector file; the `proxy_run` output; the proxy report.

## Depends on, and feeds

Depends on the drafter's candidates and the proxy set of real files, approved by Jon and downloaded by the orchestrator. Feeds the drafter and Jon.

## Interactions

With the drafter through the candidate file and the report, by way of the orchestrator.

## Tools

| When | Run | If it fails |
| --- | --- | --- |
| To get hit counts and samples for the candidates | `proxy_run --detectors FILE.py --files LIST --seed N --sample K` | A refused file is a stop and raise; never run the detectors another way |

## Guardrails

**Enforced:** the detectors parse and never run the files they read; `proxy_run` refuses a file whose checksum changed, so every reader judges the same evidence, and refuses a file from the held-back set.

**Instructed:** the detectors are throwaway and are never copied into a checker; only files whose licence allows it are used, with their source recorded; classify each hit, never just count hits.

## Done when

Every marked rule has a recommendation backed by classified hits, and running `proxy_run` again gives the same output.

## Stop and raise

No real code is available for a rule (report it as "not tested on real code"; this does not block the other rules); a rule that flags most of the acceptable code.

## Report

`task`, `files_changed`, `rules` (each with hits per set and the recommendation), `not_proved`, `raised`.

## Proposed definition

```yaml
name: proxy-tester
description: Use this during the standard phase to test draft rules with rough detectors on pinned real code and recommend keep, narrow or drop. Not for checker code.
tools: Read, Glob, Grep, Write, Bash
model: sonnet
effort: high
maxTurns: 60
```
