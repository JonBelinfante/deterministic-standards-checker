# Java decision 015. Readings from the acceptance phase

Status: **decided by Jon on 29 December 2026.** One reading is recorded so far (LAMBDA-005); the other is added when Jon answers it.

## LAMBDA-005: the position of a finding when the receiver is in brackets

The standard says a LAMBDA-005 finding is at the first token of the chain. For `(list.stream()).map(...)` the checker reports the first token inside the brackets, `list`, not the opening bracket. Jon decided to keep this (29 December 2026).

## Why

The rule judges the stream chain, and the brackets only group its source. Moving the finding to the bracket would be a behaviour change to one rule (a new sample, a re-freeze, a changelog entry and a new branch-gate run) to move a finding by one column in a case that is almost never written.

## What follows

- No code, sample or standard text changes.
- The definition of done records the answer (item 8).

## Option for Jon

Put the finding on the opening bracket. It is a rule change through the clause author, the implementer and the verifier. Not recommended.
