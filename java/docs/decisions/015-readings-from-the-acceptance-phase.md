# Java decision 015. Readings from the acceptance phase

Status: **decided by Jon on 29 December 2026.** Two readings are recorded: LAMBDA-005 and a package annotation.

## LAMBDA-005: the position of a finding when the receiver is in brackets

The standard says a LAMBDA-005 finding is at the first token of the chain. For `(list.stream()).map(...)` the checker reports the first token inside the brackets, `list`, not the opening bracket. Jon decided to keep this (29 December 2026).

## Why

The rule judges the stream chain, and the brackets only group its source. Moving the finding to the bracket would be a behaviour change to one rule (a new sample, a re-freeze, a changelog entry and a new branch-gate run) to move a finding by one column in a case that is almost never written.

## A step or assignment in a package annotation

In `@A(x++) package a;` IMM-001 counts the step as a change outside construction, and a creation in such an annotation is judged by CONC-001 as outside a factory. Jon decided to accept this as built, with no exemption (29 December 2026). The texts already read this way, and an exemption would add a special case to two rules for a case that is almost never written.

## What follows

- No code, sample or standard text changes.
- The definition of done records both answers (item 8).

## Options for Jon

- Put a LAMBDA-005 finding on the opening bracket. It is a rule change through the clause author, the implementer and the verifier. Not recommended.
- Exempt annotation arguments from IMM-001 and CONC-001. It is a rule change to two rules. Not recommended.
