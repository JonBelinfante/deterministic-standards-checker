# Java standard: proxy test 3 (JAV-NAME-011, a verb-first method name)

Task java-proxy-3. One rule, JAV-NAME-011 (marked DRAFT in `java-standard-candidates.json`). The proxy set only (1,332 files in spring-petclinic, jsoup, langchain4j-core and tomcat), seed 1, sample size 20. No held-back file was opened. The detectors are throwaway and are in `java/docs/design/proxy/` (`name011_core.py` is the detector; the other `name011_*.py` files count first words).

## What was tested

A method name fails when its first word (the letters before the first upper-case letter or digit) is not on the pinned list of verbs, which is copied from the draft into `VERBS` in `name011_core.py`. Not judged: constructors, `@Override` methods, `main`, a no-parameter method named like a field or record component of its own class, every method of a type whose name ends in `Builder`. Test files are skipped (profiles A and L). The detector also reads abstract and interface methods (a header ending in `;`).

## Result

`problems` and `unreadable` were empty in every run.

| Scope | Hits | Files with a hit |
| --- | --- | --- |
| All four repositories | 1,949 | 576 of 1,332 |
| spring-petclinic | 5 | 5 |
| jsoup | 562 | 67 |
| langchain4j-core | 772 | 274 |
| tomcat | 610 | 230 |

The per-repository hits (5 + 562 + 772 + 610) and files add up to the overall figures.

The rule is almost silent on the Spring sample (5 hits) and loud on the three libraries. Of the five petclinic hits I read one in full: `minVisitDate`, a `@ModelAttribute` provider that returns a value under a noun name. The first words of the others include `welcome` and `locale`.

## Share of the hits I read that is acceptable

The tool gave 20 hits, spread over the repositories. I read each in its file. I class a noun-named method as a true finding, because the standard asks for verbNoun names (`getAccount`), including a fluent setter such as `parser(Parser)`.

| Reading | Count | Which |
| --- | --- | --- |
| Acceptable code | 12 of 20 (60 per cent) | nine verbs missing from the list (`preserveWhitespace`, `next(Node)`, `captureContext`, `populatePetTypes`, `destroyMBean`, `destroyMBeanUserDatabase`, `unmanageApp`, `digest`, `populatePort`), the callback prefix in `onResponse`, `builder()` twice (a static factory idiom) |
| True finding (a noun-named method) | 8 of 20 (40 per cent) | `sameType`, `charset()`, `nextElementSiblings`, `codepointsForName`, `defaultRoute()`, `modelName()`, `arguments(String[])`, and the fluent setter `parser(Parser)` in jsoup's `Connection.Request` |

Twenty is a small sample, and it leans towards tomcat. The word counts below are a firmer measure over all 1,949 hits and give a lower share.

## The words that fail

I counted the first word of every failing name, one key per word, in batches. Word keys, then runs that report only words not yet counted, then a run that reports words reaching 5 and 10 occurrences, give an exact count for 1,411 of the 1,949 hits. The other 538 hits (28 per cent) are a long tail of about 340 distinct words that each occur fewer than 5 times. I decoded about a third of the tail's distinct words to judge what the tail holds.

Words marked `*` are cut at eight letters by the method, so they cover the word and its longer forms. `populate` and `unescape` were checked by exact key (12 and 10).

### The 30 commonest first words that fail

| Rank | First word | Hits | What it is |
| --- | --- | --- | --- |
| 1 | builder | 147 | the static factory `builder()` (in 132 files) |
| 2 | on | 86 | the callback prefix `onResponse`, `onError` |
| 3 | success | 29 | noun |
| 4 | recycle | 27 | verb missing from the list (tomcat) |
| 5 | chat | 26 | noun |
| 6 | attribute | 24 | noun (`attribute` 19, `attributes` 5; jsoup) |
| 7 | next | 22 | position word (`next`, `nextSibling`) |
| 8 | tool | 21 | noun |
| 9 | destroy | 20 | verb missing from the list |
| 9 | model | 20 | noun |
| 9 | value | 20 | noun |
| 12 | text | 18 | noun |
| 13 | data | 17 | noun |
| 14 | failure | 16 | noun |
| 14 | new | 16 | factory idiom (`newBuilder` and the like) |
| 16 | user | 15 | noun |
| 17 | deploy | 14 | verb missing from the list |
| 17 | equals | 14 | `equals(Object)` written without `@Override` (13 files, for example `IsGreaterThan.java` line 61) |
| 17 | escape | 14 | verb missing from the list (jsoup) |
| 17 | html | 14 | noun (abbreviation) |
| 17 | member | 14 | noun |
| 17 | message | 14 | noun |
| 23 | ssl | 13 | noun (abbreviation) |
| 24 | async | 12 | adjective |
| 24 | authenticate | 12 | verb missing from the list (tomcat `Realm`) |
| 24 | fatal | 12 | adjective used as a name |
| 24 | invocation* | 12 | noun |
| 24 | name | 12 | noun |
| 24 | populate | 12 | verb missing from the list |
| 30 | default | 11 | adjective used as a name (`defaultX`) |

Eight more first words occur exactly 10 times: attr, background*, expire, not, provider, response, setup and unescape. The tail holds more verbs that are plainly missing from the list, for example rebase, unmark, chomp, probe, cast, escalate, mkdir, reuse, assemble, decorate, obtain, persist, exclude, activate, manage, migrate, withdraw, forget, replicate, deny, interrupt, prevent, estimate, follow, reconfigure, substitute, uninstall, and the British `serialise` (only `serialize` is listed).

### Plain nouns or verbs missing from the list

I sorted every failing first word by hand. The 1,411 counted hits are classed exactly (by my judgement of each word). The tail is classed only for the words I decoded.

| Group | Hits | Share of 1,949 |
| --- | --- | --- |
| Verbs missing from the list, counted words (recycle, destroy, deploy, escape, authenticate, populate, expire, unescape, setup, traverse, embed, retrieve, evict and others) | 259 | 13 per cent |
| Verbs missing from the list, tail words I decoded | 54 | 3 per cent |
| Third-person verb forms (`equals` 14, `starts`, `ends`, `wants`, `does`, `exists`) | 25 | 1 per cent |
| Idioms: `builder()`, the `on` prefix, `new...` | 249 | 13 per cent |
| Plain nouns, counted words | 527 | 27 per cent |
| Abbreviations used as nouns (html, ssl, jmx, json, url, id, max, attr, ai, css, xml, gc, hex, mcp) | 83 | 4 per cent |
| Adjectives and participles (async, fatal, default, failed, expired, received, current, supported, local, internal and others) | 159 | 8 per cent |
| Position words (next, previous, first, last, top, head, tail) | 53 | 3 per cent |
| Prepositions and negations (by, for, in, not, no, after, before, pre, will) | 46 | 2 per cent |
| Noun or verb (score, access) | 13 | 1 per cent |
| Tail words I did not recognise as verbs | 481 | 25 per cent |

The rows add up to 1,949 (three tail hits are verb forms and are in the verb-form row).

The answer to "nouns or missing verbs": of the 1,949 hits at least 313 (16 per cent) are verbs missing from the list and at least 610 (31 per cent) are plain nouns or noun abbreviations. The decoded part of the tail was about a third verbs, so if the rest of the tail is alike, the verbs are about 400 (about 21 per cent) and the plain nouns about 950 (about half). Those two figures are estimates; the two lower bounds are exact. Nouns outnumber the missing verbs by about two to one.

Only about 29 per cent of the 1,949 hits are verbs, verb forms or idioms that I recognised by word. The 60 per cent from the 20 hits I read is higher because those 20 contain nine verbs from tomcat and jsoup.

### The count if the common verbs were added to the list

| Change to the list | Hits left |
| --- | --- |
| None | 1,949 |
| Add the nine base verbs that occur 10 or more times (recycle 27, destroy 20, deploy 14, escape 14, authenticate 12, populate 12, expire 10, unescape 10, setup 10) | 1,820 |
| The same, and `equals` (14, a verb form that occurs 10 or more times) | 1,806 |
| Also exempt the `on` prefix (86), `builder` (147) and `new...` (16) | 1,557 |
| Add every first word that occurs 10 or more times, nouns included (38 words, about 780 hits) | about 1,170 |
| Add every verb and verb form I recognised (338 hits) and exempt the idioms (249) | 1,362 |

Adding the verbs removes at most a tenth of the hits. The list is open-ended: about one tail word in three is a verb the list lacks. Most of the hit count is nouns.

## What the detector gets wrong

- `equals(Object)` without `@Override` (generated code, for example langchain4j's `IsGreaterThan`) fails because `equals` is not on the list. `hashCode` and `toString` pass by their first words (`hash`, `to`).
- The cut at eight letters merges a word with its longer forms (`invocati`, `backgrou`).
- The method finder is a pattern over the text, not a parser. Two methods on one line count once.
- The record-accessor exemption spares only a no-parameter method named like a field of its own class. `charset()`, `modelName()` and `defaultRoute()` return something else, so they fail.

## Recommendation

Narrow. Do not keep the rule as drafted, and do not drop it.

1. The list is too short. Add the verbs found here (at least the nine that occur 10 or more times, and the tail verbs above), including British spellings (`serialise`, `finalise`). This removes a tenth to a fifth of the hits, not most of them.
2. Do not judge a method with the signature of an `Object` method (`equals`, `hashCode`, `toString`), whether or not it carries `@Override`. The draft list already holds third-person forms (`contains`, `matches`), so leaving out `equals`, `starts`, `ends` and `exists` is inconsistent inside the draft.
3. Exempt, or add to the list, the idioms that make up 13 per cent: the static factory `builder()` and `new...`, and the callback prefix `on`. The draft list already holds `as`, `of`, `from`, `to` and `with`, which are not verbs either.
4. Keep flagging noun-named methods (`name()`, `value()`, `text()`, `data()`, `model()`, `success()`, fluent setters). They are about half of the hits and they are what a verbNoun standard (`getAccount`, not `account`) is meant to catch. The Spring sample produces 5 hits, so the rule is quiet where names already start with a verb.

## Reading for Jon

Noun-named accessors and fluent setters, the largest group of hits. Options:

- Flag them all, as the draft does (strict verbNoun). About half of the 1,949 hits in the three libraries, each a true finding against the draft's intent but idiomatic in jsoup's fluent API and langchain4j.
- Exempt a no-parameter method with a noun name that returns a value, and a one-parameter fluent setter that returns its own type. The rule then judges only methods that take action.

Recommendation: the first. You stated that method names follow verbNoun, and an exemption for nouns would let `account()` through. The cost is a long list of findings in library-style code, which is a reason to make the pinned list complete before approval, not a reason to exempt the nouns.

## What this test does not show

- Whether a checker with a real parser gives the same counts. This is a pattern over text.
- The 538 hits in the tail (28 per cent). I decoded about a third of its distinct words and judged the rest by that third.
- Whether four public repositories, three of them libraries, stand for the code the standard will be used on. The Spring sample is one small application.
- Anything about profiles other than A and L, or about the other rules.
- The shares of verbs and nouns are my judgement of each word, not a dictionary check.

## Files

- `/Users/jonbelinfante/sourceCode/deterministic-standards-checker/java/docs/design/proxy/name011_core.py`: the detector and the pinned list.
- `name011_a.py`: the overall and per-repository counts.
- `name011_d1.py` to `name011_d5.py`: first words by letter, encoded.
- `name011_p1.py` to `name011_p4.py`: counts of single words.
- `name011_res.py`, `name011_res2.py`: words not yet counted, and words reaching 5 or 10 occurrences.
- `name011_v.py`, `name011_v2.py`: the buckets (verbs, verb forms, idioms, nouns and the rest) and the exact words.
