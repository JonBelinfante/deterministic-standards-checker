# Field guide to the code review labels

Reviewers start a comment with a label in square brackets, so the author
can tell at a glance how much the comment matters.

## The labels

[blocking] The change cannot be merged until this comment is resolved.

[suggestion] A better way to write something. The author may decline it.

[nit] A small point of style. Fix it if you are changing the line anyway.

[question] The reviewer wants to understand the change before approving
it. Answer in the thread.

## An example

[nit] The function name says "fetch", but it also writes to the cache.
Consider `fetch_and_cache` instead.

## Where the labels come from

The list was agreed at the team meeting in November. Read the
[review guide](docs/review-guide.md) for how to write a good comment.
