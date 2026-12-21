# python-kind: library
"""Clauses for the BODY rules.

BODY clauses (standard section 5): (rule, 0, what the clause says,
pass case, fail case).
"""

__all__ = ["CLAUSES"]

BODY_001 = "BODY-001"

BODY_002 = "BODY-002"

BODY_003 = "BODY-003"

BODY_004 = "BODY-004"

EMAIL_PASSES = "email-in-code-and-link"

CLAUSES = [
    (
        BODY_001,
        0,
        "A fenced code block whose info string has a first word names its"
        " language; one with no info string fails at its first backtick",
        "fence-named",
        "fence-no-info-string",
    ),
    (
        BODY_001,
        0,
        "An info string of spaces only has no first word; spaces before"
        " the word do not matter",
        "info-string-leading-spaces",
        "info-string-spaces-only",
    ),
    (
        BODY_001,
        0,
        "Any first word names it, `text` included; a word on the line"
        " after the fence is content and names nothing",
        "fence-named-text",
        "language-word-on-next-line",
    ),
    (
        BODY_001,
        0,
        "Every fenced code block is judged, and each unnamed one is its"
        " own finding",
        "two-fences-named",
        "later-fences-unnamed",
    ),
    (
        BODY_001,
        0,
        "A fence of tildes is a fenced code block too, judged at its"
        " first tilde",
        "tilde-fence-named",
        "tilde-fence-unnamed",
    ),
    (
        BODY_001,
        0,
        "A fenced code block in a list item is judged, at its first"
        " backtick after the list marker",
        "fence-in-list-named",
        "fence-in-list-unnamed",
    ),
    (
        BODY_001,
        0,
        "A fenced code block in a block quote is judged, at its first"
        " backtick after the quote marker",
        "fence-in-quote-named",
        "fence-in-quote-unnamed",
    ),
    (
        BODY_001,
        0,
        "A fence indented three spaces is still a fence; four spaces make"
        " an indented code block, which is not a fenced code block",
        "indented-four-not-a-fence",
        "fence-indented-three-unnamed",
    ),
    (
        BODY_001,
        0,
        "A fence that is never closed is still a fenced code block",
        "unclosed-fence-named",
        "unclosed-fence-unnamed",
    ),
    (
        BODY_001,
        0,
        "Only the opening fence names the language: fence-like lines in"
        " the content, with or without a word, name nothing",
        "inner-fence-line-is-content",
        "word-on-closing-fence-line",
    ),
    (
        BODY_002,
        0,
        "A bullet list marked `-` passes; one marked `*` fails once, at"
        " its first item's marker",
        "dash-list",
        "star-list",
    ),
    (
        BODY_002,
        0,
        "A bullet list marked `+` fails",
        "dash-list-loose",
        "plus-list",
    ),
    (
        BODY_002,
        0,
        "A change of marker starts a new list, and only the list not"
        " marked `-` fails",
        "dash-lists-apart",
        "marker-change-starts-new-list",
    ),
    (
        BODY_002,
        0,
        "A nested bullet list is judged on its own, at its first marker",
        "nested-dash-list",
        "nested-star-list",
    ),
    (
        BODY_002,
        0,
        "A bullet list in a block quote is judged, at its first marker",
        "quote-dash-list",
        "quote-star-list",
    ),
    (
        BODY_002,
        0,
        "An ordered list is not a bullet list, but a bullet list nested"
        " in it is judged",
        "ordered-list",
        "ordered-list-with-star-sublist",
    ),
    (
        BODY_002,
        0,
        "A thematic break of `*` is not a list",
        "star-thematic-break",
        "star-item-after-thematic-break",
    ),
    (
        BODY_002,
        0,
        "A `*` that opens emphasis at the start of a line is not a list"
        " marker; a `*` followed by a space is",
        "emphasis-at-line-start",
        "star-space-is-list",
    ),
    (
        BODY_002,
        0,
        "A `*` inside a code block is not a list marker",
        "star-in-fenced-code",
        "star-list-after-code",
    ),
    (
        BODY_003,
        0,
        "An image with alternative text passes; one with nothing between"
        " `![` and `]` fails at its `!`",
        "image-described",
        "image-empty-alt",
    ),
    (
        BODY_003,
        0,
        "One character of alternative text is enough; one space alone"
        " is not",
        "image-one-character-alt",
        "image-one-space-alt",
    ),
    (
        BODY_003,
        0,
        "Alternative text of several spaces fails; spaces around words"
        " do not",
        "image-alt-with-spaces-around",
        "image-spaces-alt",
    ),
    (
        BODY_003,
        0,
        "An image inside a link, such as a badge, is judged",
        "badge-described",
        "badge-empty-alt",
    ),
    (
        BODY_003,
        0,
        "Every image is judged, and each one without alternative text is"
        " its own finding",
        "two-images-described",
        "two-images-empty",
    ),
    (
        BODY_003,
        0,
        "A reference image is an image; the same brackets with no"
        " definition are text, not an image",
        "empty-brackets-no-definition",
        "reference-image-empty-alt",
    ),
    (
        BODY_003,
        0,
        "An image written in a code span is not an image",
        "empty-alt-in-code-span",
        "empty-alt-beside-code-span",
    ),
    (
        BODY_003,
        0,
        "An escaped `!` before brackets makes a link, not an image",
        "escaped-bang-is-link",
        "image-after-escaped-bang",
    ),
    (
        BODY_003,
        0,
        "An image in a heading is judged",
        "image-in-heading-described",
        "image-in-heading-empty-alt",
    ),
    (
        BODY_003,
        0,
        "Alternative text of only a tab is blank; a tab beside a word"
        " is not",
        "image-alt-tab-before-word",
        "image-alt-tab-only",
    ),
    (
        BODY_003,
        0,
        "Alternative text of only a line ending is blank; a line ending"
        " between words is not",
        "image-alt-line-ending-between-words",
        "image-alt-line-ending-only",
    ),
    (
        BODY_003,
        0,
        "Alternative text of spaces, tabs and line endings mixed is"
        " blank; the same around a word is not",
        "image-alt-mixed-blank-around-word",
        "image-alt-mixed-blank",
    ),
    (
        BODY_004,
        0,
        "`https://` in text is a bare URL, reported at the first letter"
        " of its scheme; in an autolink it is not",
        "url-in-autolink",
        "bare-https-url",
    ),
    (
        BODY_004,
        0,
        "`http://` in text is a bare URL; in a link it is not",
        "url-in-link",
        "bare-http-url",
    ),
    (
        BODY_004,
        0,
        "Either scheme in any letter case is a bare URL",
        "upper-case-autolink",
        "bare-url-upper-case",
    ),
    (
        BODY_004,
        0,
        "A URL as a link's text, destination or title is inside a link;"
        " brackets that do not make a link leave it in text",
        "url-in-link-parts",
        "link-with-space-is-not-a-link",
    ),
    (
        BODY_004,
        0,
        "A URL in an image's description or destination is inside an"
        " image; text after the image is text",
        "url-in-image",
        "url-after-image",
    ),
    (
        BODY_004,
        0,
        "A URL in a code span or a code block is not in text; a backtick"
        " with no closing one makes no code span",
        "url-in-code",
        "unclosed-backtick",
    ),
    (
        BODY_004,
        0,
        "The text of a heading is text",
        "heading-with-autolink",
        "heading-with-bare-url",
    ),
    (
        BODY_004,
        0,
        "Emphasis does not hide text",
        "emphasised-autolink",
        "emphasised-bare-url",
    ),
    (
        BODY_004,
        0,
        "Text in a list item or a block quote is text",
        "url-in-list-and-quote-autolinks",
        "bare-url-in-list-and-quote",
    ),
    (
        BODY_004,
        0,
        "Each bare URL is its own finding, two on one line included",
        "two-autolinks-one-line",
        "two-bare-urls-one-line",
    ),
    (
        BODY_004,
        0,
        "Raw HTML is not text, but the text between two HTML tags is",
        "url-in-html-block",
        "url-between-html-tags",
    ),
    (
        BODY_004,
        0,
        "A link reference definition is not text; the same line"
        " continuing a paragraph is",
        "url-in-definition",
        "definition-line-in-paragraph",
    ),
    (
        BODY_004,
        0,
        "Text is searched as written: an escaped colon breaks the scheme,"
        " an escape after it does not",
        "escaped-colon",
        "escape-after-scheme",
    ),
    (
        BODY_004,
        0,
        "An email autolink is an autolink, and a URL beside it is still"
        " judged",
        "email-and-url-autolinks",
        "email-autolink-and-bare-url",
    ),
    (
        BODY_004,
        0,
        "Angle brackets that do not make an autolink leave the URL in" " text",
        "autolink-mid-sentence",
        "not-an-autolink",
    ),
    (
        BODY_004,
        0,
        "Only `http://` and `https://` are searched for URLs: other"
        " schemes and incomplete prefixes pass, the scheme alone fails",
        "other-schemes",
        "scheme-alone",
    ),
    (
        BODY_004,
        0,
        "When the searched string follows other scheme characters, it is"
        " still a bare URL, reported at the `h` of `http` or `https`",
        "scheme-prefix-autolink",
        "scheme-prefix-bare-url",
    ),
    (
        BODY_004,
        0,
        "A bare email address is reported at the first character of its"
        " name; in a code span, a link, a link's text or an autolink it"
        " is not",
        EMAIL_PASSES,
        "bare-email",
    ),
    (
        BODY_004,
        0,
        "Each bare email address is its own finding, a name with dots,"
        " a plus sign or an underscore and a domain of many labels"
        " included",
        EMAIL_PASSES,
        "two-bare-emails-one-line",
    ),
    (
        BODY_004,
        0,
        "An email address in a heading, a list item or a block quote is"
        " text, and so is one inside emphasis or beside an image",
        EMAIL_PASSES,
        "bare-email-in-heading-list-and-quote",
    ),
    (
        BODY_004,
        0,
        "A bare URL and a bare email address on one line are each"
        " reported",
        "email-and-url-autolinks",
        "email-after-url",
    ),
    (
        BODY_004,
        0,
        "The full stop that ends a sentence is not part of the domain",
        EMAIL_PASSES,
        "email-before-full-stop",
    ),
    (
        BODY_004,
        0,
        "Emphasis does not hide an email address",
        EMAIL_PASSES,
        "emphasised-email",
    ),
    (
        BODY_004,
        0,
        "An email address after an image is text",
        EMAIL_PASSES,
        "email-after-image",
    ),
    (
        BODY_004,
        0,
        "A word that holds `://` is a URL: an `@` in it is not a second"
        " finding",
        EMAIL_PASSES,
        "email-in-url",
    ),
    (
        BODY_004,
        0,
        "Text with an `@` is not an address without a name, a domain"
        " with a dot, labels that fit, and a last label of two or more"
        " letters; an escaped `@` has no name",
        "not-an-email",
        "bare-email",
    ),
]
