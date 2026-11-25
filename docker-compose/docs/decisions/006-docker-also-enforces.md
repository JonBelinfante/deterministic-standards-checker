# 006. Rules that overlap the schema stay as named rules

Status: **superseded by decision 002.** Recorded 15 November 2026.

Docker is no longer used, so no rule duplicates a Docker check. The JavaScript Object Notation (JSON) schema cannot express references (a network, volume, config or secret must be defined) or the image-or-build requirement, so STRUCT-002 does not duplicate NETWORK-001, VOLUME-001, CONFIG-001, SECRET-001 and SERVICE-001. Where the schema and a named rule both reject the same input, the checker reports both. It does not suppress duplicates, because a suppression is a waiver (functional requirement F5).
