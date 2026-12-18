# Release stages

Every release passes through four stages, one after another. The status
line in the build log names them in order, with a bar under each stage
that has finished:

fetch | build | test | publish
----- | ----- | -----

In this run three stages have finished and the publish stage is still
running.

## Reading the log

To see only the failed stages, filter the log with `grep FAILED | sort`.
To find the lines of two stages at once, search for build | test with
the search box set to match patterns.

## When a stage fails

- A failed fetch is retried three times.
- A failed build or test stops the release.
- A failed publish can be run again on its own.
