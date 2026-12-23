# Java decision 014. The long lines LAY-005 lets through

Status: **decided by Jon on 23 December 2026 (Q94 and Q117).**

## Decision

LAY-005 fails a line longer than 100 characters, and lets four kinds of line through:

1. A `package` or `import` line.
2. A content line inside a text block: a line between its opening and closing delimiters. The lines that hold the delimiters are judged (Q117).
3. A line whose only content is a URL.
4. A comment line whose only content, besides its comment marker (`//`, `*` or `/**`) and blanks, is one URL (Q94). A Javadoc line that holds only `*` and one URL is one.

A URL is text that begins `http://` or `https://`. No other scheme counts (Q117).

The standard's LAY-005 text carries all four. The position of a finding is column 101 of the line, as before.

## Why

A URL cannot be broken at a chosen place without changing it, so a line that holds only a URL has no fix that keeps it intact. The same is true of a comment line that holds a marker and one URL (Q94). Q117 narrowed "URL" to the two schemes `http://` and `https://`, so that no list of other schemes is needed, and fixed which text-block lines are exempt, so that the delimiter lines are still held to the limit.

## What follows

- The F-7 check `is_only_url` follows the standard's text (the state file records this under the follow-up to Q94).
- The golden samples of LAY-005 follow the text above. The state file lists a sample for the marker-and-URL exemption as still to do when this record was written.
- The standard's version history records the amendments of 23 December 2026.

## Option for Jon

Count every URL scheme. It needs a list of schemes, and the list is never complete. Not recommended.
