# Dockerfile decision 006. Rules are selected by target; Windows is a later profile

Status: **agreed by Jon, 21 November 2026.** Follows Jon's decision on 21 November 2026 (Dockerfile decision 001, item 7).

## Decision

1. Every rule declares the **targets** it applies to. Version 1 has two values: `linux` and `any`. A rule marked `linux` is **not applicable** to a Windows file. It produces no finding and cannot fail the file. It is listed under `rulesNotApplicable`, so nothing is skipped silently. This is not a waiver: nothing a file says selects the target.
2. The checker **reads the target from the file**. It does not take it from the caller or guess it. The target is `windows` if any `FROM` reference starts `mcr.microsoft.com/windows` or the `escape` directive is a backtick. Otherwise, it is `linux`. The verdict records the target of each file.
3. The generic rules (`any`) judge every file: STRUCT-001 to STRUCT-004 and STRUCT-007. STRUCT-007 fails a Windows file as **unsupported by this version**, with that wording in its reason.
4. A Windows profile (`dockerfile-windows`), for example .NET Framework on `servercore` and Internet Information Services (IIS), is planned. It adds rules whose target is `windows`, with its own corpus, and needs no change to the architecture. It is built only when Jon asks.

## Why

Without the target, a Windows file would be judged by Linux rules (`chmod`, `apt`, `USER 10001`) and fail for the wrong reasons. With it, a Windows file fails once, for the right one, and the Linux rules stay silent. It is the same mechanism as the Bash tiers: applicability decided by a fact in the file.

## Consequence

The catalogue (`rules.json`) has a `targets` field per rule, a test checks that every rule names one, and the golden runner runs each sample under the target its rule names.
