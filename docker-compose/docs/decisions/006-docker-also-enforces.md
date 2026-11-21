# 006. Rules that overlap the schema stay as named rules

Status: **superseded by decision 002.** Recorded 15 November 2026.

Docker is no longer used, so no rule duplicates a Docker check. The JSON schema cannot express references (a network, volume, config or secret must be defined) or the image-or-build requirement, so NETWORK-001, VOLUME-001, CONFIG-001, SECRET-001 and SERVICE-001 are not duplicated by STRUCT-002. Where the schema and a named rule do both reject the same input, both are reported; duplicates are not suppressed, because a suppression is a waiver (F5).
