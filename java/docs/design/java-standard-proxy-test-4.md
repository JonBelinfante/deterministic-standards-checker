# Java standard: proxy test 4 (JAV-NAME-011 on its final text)

Task java-proxy-4. One rule, JAV-NAME-011, on its final text in `java/docs/rules-approved.json` and the pinned verb list (about 450 verbs) in `java/docs/java-standard.md`, Pinned lists. The proxy set only (1,332 files in spring-petclinic, jsoup, langchain4j-core and tomcat), seed 1, sample size 20. No held-back file was opened. The detectors are throwaway and are in `java/docs/design/proxy/` (files `name011f_*.py`; `name011f_core.py` is the detector and holds the pinned list). Nothing in the standard, the candidate list or a rule text was edited.

## What was tested

The final text: a method name starts with a verb, its first word (the letters before the first upper-case letter or digit) being on the pinned list. Not judged: a constructor; a method annotated `@Override`; `main`; `equals(Object)`, `hashCode()` and `toString()` with or without `@Override`; `builder()` with no parameters; a method whose first word is `on` or `new`; a no-parameter method named like a field or record component of its own class; every method of a type whose name ends in `Builder`. Profiles A and L, so test files are skipped. The detector also reads abstract and interface methods.

## Result, compared with the first test

`problems` and `unreadable` were empty in every run.

| Scope | Hits now | Files now | Hits in test 3 | Files in test 3 |
| --- | --- | --- | --- | --- |
| All four repositories | 1,411 | 404 of 1,332 | 1,949 | 576 |
| spring-petclinic | 3 | 3 | 5 | 5 |
| jsoup | 490 | 63 | 562 | 67 |
| langchain4j-core | 513 | 159 | 772 | 274 |
| tomcat | 405 | 179 | 610 | 230 |

The per-repository hits (3 + 490 + 513 + 405) and files (3 + 63 + 159 + 179) add up to the overall figures. The final text removes 538 hits (28 per cent): 249 idioms (`builder()` 147, `on` 86, `new` 16), 14 `equals`, and about 275 hits of verbs that are now on the list. langchain4j gains most (772 to 513). That 1,411 is also the number of hits whose first word I counted exactly in test 3 is a coincidence (1,949 = 1,411 + 538).

## The 30 commonest first words that still fail

I counted every first word that reaches 5 or more hits, exactly (84 words, 759 hits). The run that finds those words keeps module state, and a check key shows `proxy_run` uses one module state for all 1,332 files, so no word with 5 or more hits is missing. The other 652 hits (46 per cent) are in a tail of about 380 distinct words with fewer than 5 hits each.

| Rank | First word | Hits | Class |
| --- | --- | --- | --- |
| 1 | success | 29 | noun (static factories `success()`, `successWith...`; 9 are the bare name) |
| 2 | chat | 26 | verb missing from the list (14 are `chat(...)`); the other 12 are noun compounds |
| 3 | next | 22 | position word (`nextSibling`, `nextAll`) |
| 4 | tool | 21 | noun |
| 5 | model | 20 | noun |
| 5 | value | 20 | noun (accessors; 3 are annotation elements) |
| 7 | attribute | 19 | noun (jsoup; `attributes` is 5 more) |
| 8 | text | 18 | noun |
| 9 | data | 17 | noun |
| 10 | failure | 16 | noun (static factory) |
| 11 | user | 15 | noun |
| 12 | html | 14 | noun (abbreviation) |
| 12 | member | 14 | noun |
| 12 | message | 14 | noun |
| 15 | ssl | 13 | noun (abbreviation) |
| 16 | async | 12 | adjective |
| 16 | fatal | 12 | noun (static factory, 8 are the bare name) |
| 16 | invocation | 12 | noun |
| 16 | name | 12 | noun |
| 20 | default | 11 | adjective |
| 21 | attr | 10 | noun |
| 21 | background | 10 | noun (`backgroundProcess`) |
| 21 | not | 10 | negation (a predicate combinator) |
| 24 | first | 9 | position word |
| 24 | max | 9 | noun |
| 24 | provider | 9 | noun |
| 24 | received | 9 | participle |
| 24 | response | 9 | noun |
| 24 | source | 9 | noun |
| 30 | (eight words tied on 8) | 8 each | anything, child, embed, internal, last, method, score, tag. `embed` and `score` are verbs missing from the list. |

Of the 29 words with 9 hits or more, 28 are nouns, adjectives, participles, position words or a negation, and one (`chat`) is a verb missing from the list. Of the eight words tied at 30th place, two are missing verbs. Over all 37 words with 8 hits or more: 3 missing verbs, 34 non-verbs, no exempt idiom wrongly flagged.

### Verbs still missing from the list that occur 5 or more times

| Verb | Hits | Note |
| --- | --- | --- |
| chat | 26 | 14 are the bare `chat(...)` of `ChatModel` |
| embed | 8 | `EmbeddingModel` |
| score | 8 | `ScoringModel`, `scoreAsync` |
| deserialize | 7 | the list has `serialize` and `serialise` but not `deserialize` |
| moderate | 6 | `ModerationModel` |
| access | 5 | tomcat: `access()`, `accessEntry()`, `accessJMXValue()` |
| guess | 5 | tomcat |
| ingest | 5 | `EmbeddingStoreIngestor` |

These eight give 70 hits (1,341 would remain if all eight were added). Adding a verb also lets its noun-like compounds through, because only the first word is read: adding `chat` passes `chatModel` and the other 11 compounds, and `score`, `embed` and `access` do the same on a smaller scale.

Verbs below 5 hits that I saw or counted exactly: attempt 2, augment 2, mutate 4, unload 2, tell 2, deallocate 1, collapse 1, passivate 1, defrag 1, tidy 1, diff 1, empty 4, rewind 3, service 3 (28 hits), and `equals(...)` and `equalsIgnoreAsciiCase` 3, which are verb forms the list lacks.

### Exempt idioms wrongly flagged

7 hits (0.5 per cent), none in the top 30:

- `builder(ChatModel)`, `builder(StreamingChatModel)` and `builder(String)` and one more overload: 4 hits. The text exempts `builder()` with no parameters only.
- `value()` in an annotation type: 3 hits (all three failing methods in annotation types are `value`). The language names the element.

### Split of the 1,411 hits

| Group | Hits | Share |
| --- | --- | --- |
| Verbs missing from the list, counted words (the eight above, `chat` as its 14 bare uses) | 58 | 4 per cent |
| Verbs missing from the list, tail words (28 counted exactly; about 90 by extrapolating 13 verbs in 100 decoded tail words) | about 90 (estimate) | about 6 per cent |
| Exempt idioms wrongly flagged | 7 | 0.5 per cent |
| Prepositions and negations (not, in, by, no, before, after, pre) | 44 | 3 per cent |
| Position words (next, first, last, previous) | 44 | 3 per cent |
| Adjectives and participles (async, default, received, modified, internal, local and others) | about 120 | about 8 per cent |
| Plain nouns, noun abbreviations, noun factories and the rest of the tail | about 1,050 | about 74 per cent |

Verbs missing from the list are about 10 per cent of the hits (148, of which at least 86 are exact), against 16 to 21 per cent in test 3. Plain nouns are about three quarters. The first test's idiom group (13 per cent) is gone.

## The 20 hits I read (seed 1)

I read each in its file. I class a noun-named method as a true finding, because the standard asks for verbNoun names. An acceptable hit is one the rule should not flag.

| Reading | Count | Which |
| --- | --- | --- |
| Acceptable code | 6 of 20 (30 per cent) | verbs missing from the list: `rewindToMark`, `empty()`, `chat(List)`, `scoreAsync`, `service(Request, Response)`; and the annotation element `String[] value()` in `StructuredPrompt` |
| True finding | 14 of 20 (70 per cent) | `userAgent(String)`, `charset(String)`, `id(String)`, `html(String)`, `before(String)` (fluent setters and insertion methods), `attribute(String, Class)`, `toolExecutionResultMessage(...)` (a static factory named for its type), `topP()`, `registrarOf`, `invocationParameters()`, `invocationId()`, `modified()`, `periodicEvent()`, `bufferSize()` |

Beyond the brief I read 20 hits from a second sample (seed 2), to check a small sample. All 20 are true findings: `mimeBoundary`, `lineNumber`, `charset(String)`, `elementIs`, `sourceRange`, `nextIndexOf`, `nextAll`, `metadata()`, `successWithArguments`, `methodArguments`, `response()`, `responseFormat()`, `tokenUsage()`, `jmxSet`, `webConfig`, `bToS`, `messageDataReceived`, `containedToString`, `preReadChecks`, `receivedEndOfHeaders`. Together the 40 hits I read give 6 acceptable (15 per cent), of which 5 are verbs missing from the list and 1 is an annotation element. That agrees with the word counts (about 10 per cent verbs, 0.5 per cent idioms).

The rule works as written on accessors that delegate: `EmbeddingResponse.tokenUsage()` returns `metadata.tokenUsage()`, so it is not a field of its own class and fails, while `metadata()` returns the field `metadata` and passes.

## What the detector may get wrong

- A pattern over the text, not a parser. Two methods on one line count once.
- Keys for words of eight letters or more match on the first eight letters, so `provider` and `response` read 10 in the first count and 9 exactly (`providers`, `responses` were included). The figures above are exact first words where the table says so; `attribute` and `attributes` are separate (19 and 5).
- The tail share of verbs comes from decoding 100 of its 382 distinct words, so the figure of about 90 tail hits is an estimate. The eight verbs, the 28 tail hits and the counted shares are exact for the detector.

## Recommendation

Keep. About 85 per cent of the 40 hits I read are true findings, and 14 of the 20 first-sample hits are noun-named methods, which is what a verbNoun rule is for. The acceptable remainder is small: about 10 per cent are verbs the list lacks, and 0.5 per cent (7 hits) are an idiom the text leaves out. Two optional follow-ups, each a handful of hits:

1. Add the eight verbs above to the pinned list (a list change, no rule text change).
2. Exempt an annotation-type element (3 hits) and `builder(...)` with parameters (4 hits). This is a rule-text change and needs Jon's approval.

Neither is needed to keep the rule. A tail of rarer verbs will always remain, as the rule's reason says.

## Reading for Jon

Noun-named static factories and delegating accessors, such as `success()`, `failure(...)`, `fatal(...)`, `toolExecutionResultMessage(...)` and `tokenUsage()`. They make up roughly a tenth of the hits and the text flags them. Options:

- Leave the text as it is. They are noun-named methods, which the standard rules out.
- Exempt a static factory that returns its own type, and a no-parameter accessor that returns a component's own accessor of the same name.

Recommendation: leave the text as it is. You stated that methods follow verbNoun, and either exemption would let `account()` through under another form.

## What this test does not show

- Whether a checker with a real parser gives the same counts.
- The 652 tail hits (46 per cent), which I judged by decoding 100 of their 382 distinct words and counting 14 verbs exactly.
- Whether four public repositories, three of them libraries, stand for the code the standard will be used on. The Spring sample gave 3 hits.
- Anything about other rules, or about profiles other than A and L.
- The classes of nouns, adjectives and verbs are my judgement of each word, not a dictionary check.

## Files

- `name011f_core.py`: the detector and the pinned list.
- `name011f_a.py`: overall and per-repository hits. `name011f_o.py`: the overall key alone, for the seed-2 read.
- `name011f_t.py`: words reaching 5 and 10 hits. `name011f_s.py`: the module-state check, the tail verbs and the annotation types.
- `name011f_w1.py`, `name011f_w2.py`: counts of the 84 words with 5 or more hits (prefix match for words of eight letters or more). `name011f_q.py`: exact first-word counts for those. `name011f_b.py`: how many hits of a word are the bare name. `name011f_r.py`: where a word's hits are.
- `name011f_res.py`, `name011f_tail.py`: the words with fewer than 5 hits.
