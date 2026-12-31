# python-kind: library
"""The clauses of IMP-005, one for each statement.

An import, static or not and wildcard or not, whose name starts with
`sun.`, `com.sun.` or `jdk.internal.` is a finding, at the `import`
keyword, once for each such import. The prefixes are whole parts at the
start of the name. A qualified name in code or in a string is not an
import.

An import of a type of the package `com.sun.net.httpserver` itself, or
of a member of such a type, is not judged. The part of the name after
`httpserver.` decides: an upper-case first letter is a type, a
lower-case one is a package inside it, which is judged.
"""

__all__ = ["CLAUSES"]

IMP_005 = "IMP-005"
PUBLIC_API_IMPORT = "public_api_import"
SUN_IMPORT = "sun_import"
COM_SUN_IMPORT = "com_sun_import"
JDK_INTERNAL_IMPORT = "jdk_internal_import"
NOT_PARSED = "not_parsed"
HTTPSERVER_TYPE_NAMES = "httpserver_type_names"

CLAUSES = [
    (
        IMP_005,
        0,
        (
            "An import from a public package passes; an import from "
            "sun. fails, at the `import` keyword."
        ),
        PUBLIC_API_IMPORT,
        SUN_IMPORT,
    ),
    (
        IMP_005,
        0,
        "An import from com.sun. fails.",
        PUBLIC_API_IMPORT,
        COM_SUN_IMPORT,
    ),
    (
        IMP_005,
        0,
        (
            "An import of a type of com.sun.net.httpserver itself is not "
            "judged; an import from a package inside it, "
            "com.sun.net.httpserver.spi, fails."
        ),
        "httpserver_type",
        "httpserver_spi",
    ),
    (
        IMP_005,
        0,
        (
            "An import of a member of a type of com.sun.net.httpserver, a "
            "nested type or a static member, is not judged; a static "
            "import from the package inside it fails."
        ),
        "httpserver_member",
        "httpserver_spi_static",
    ),
    (
        IMP_005,
        0,
        (
            "The package is com.sun.net.httpserver in full: com.sun.net., "
            "com.sun.net.httpserverx., com.sun.net.ssl. and "
            "sun.net.httpserver. are other packages, and fail."
        ),
        "httpserver_type",
        "httpserver_look_alikes",
    ),
    (
        IMP_005,
        0,
        (
            "Any upper-case first letter after com.sun.net.httpserver. "
            "is a type and is not judged; the name "
            "com.sun.net.httpserver with nothing after it fails."
        ),
        HTTPSERVER_TYPE_NAMES,
        "httpserver_no_type",
    ),
    (
        IMP_005,
        0,
        (
            "The wildcard import com.sun.net.httpserver.* names no type, "
            "and fails (Jon's reading of 30 December 2026)."
        ),
        HTTPSERVER_TYPE_NAMES,
        "wildcard_from_internal",
    ),
    (
        IMP_005,
        0,
        (
            "The import must be from inside the prefix: com.sun and "
            "jdk.internal with nothing after them are not judged."
        ),
        "prefix_itself",
        COM_SUN_IMPORT,
    ),
    (
        IMP_005,
        0,
        "An import from jdk.internal. fails.",
        PUBLIC_API_IMPORT,
        JDK_INTERNAL_IMPORT,
    ),
    (
        IMP_005,
        0,
        (
            "A static import from a public type passes; a static import "
            "from an internal package fails."
        ),
        "static_public_import",
        "static_import_from_sun",
    ),
    (
        IMP_005,
        0,
        "A wildcard import from an internal package fails.",
        PUBLIC_API_IMPORT,
        "wildcard_from_internal",
    ),
    (
        IMP_005,
        0,
        (
            "sun. is a whole first part: sunrise., and a later part "
            "named sun, are not internal."
        ),
        "sun_look_alikes",
        SUN_IMPORT,
    ),
    (
        IMP_005,
        0,
        (
            "com.sun. is two whole first parts: com.sunny., and "
            "com.sun later in a name, are not internal."
        ),
        "com_sun_look_alikes",
        COM_SUN_IMPORT,
    ),
    (
        IMP_005,
        0,
        (
            "jdk.internal. is two whole first parts: jdk.internals. and "
            "jdk.jfr. are not internal."
        ),
        "jdk_internal_look_alikes",
        JDK_INTERNAL_IMPORT,
    ),
    (
        IMP_005,
        0,
        (
            "An internal name written in full in code, or in a string, "
            "is not an import."
        ),
        "not_an_import",
        SUN_IMPORT,
    ),
    (
        IMP_005,
        0,
        "Once per fault: two internal imports are two findings.",
        PUBLIC_API_IMPORT,
        "two_internal_imports",
    ),
    (
        IMP_005,
        0,
        "The rule applies to a test file.",
        PUBLIC_API_IMPORT,
        "test_kind",
    ),
    (
        IMP_005,
        0,
        "A file with no valid kind line is judged too.",
        PUBLIC_API_IMPORT,
        "no_kind_line",
    ),
    (
        IMP_005,
        0,
        (
            "A file that does not parse is judged by STRUCT-001 only, "
            "and gets no finding here."
        ),
        NOT_PARSED,
        SUN_IMPORT,
    ),
]
