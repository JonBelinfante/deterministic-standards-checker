# python-kind: library
"""Clauses for the LAYOUT rules.

Version 1 clauses: LAYOUT (see v1_01_struct.py for the format).
"""

__all__ = ["CLAUSES"]

LAYOUT_001 = "LAYOUT-001"
LAYOUT_002 = "LAYOUT-002"
SERVICE_KEYS_IN_ORDER = "service-keys-in-order"
ENVIRONMENT_BEFORE_NETWORKS = "environment-before-networks"

CLAUSES = [
    (
        LAYOUT_001, 0,
        "Sections in the order services, networks, volumes, configs, secrets "
        "pass.",
        "sections-in-order",
        "networks-before-services",
    ),
    (
        LAYOUT_001, 0,
        "A section out of order is reported at its line.",
        "sections-in-order",
        "networks-before-services",
    ),
    (
        LAYOUT_001, 0,
        "Sections that are absent are skipped: `services` then `secrets` "
        "passes.",
        "sections-skipping-some",
        "secrets-before-volumes",
    ),
    (
        LAYOUT_001, 0,
        "Keys starting `x-` before `services` pass; after `services` they "
        "are reported.",
        "extension-key-first",
        "extension-key-last",
    ),
    (
        LAYOUT_001, 0,
        "A component is judged the same way.",
        "component-in-order",
        "component-out-of-order",
    ),
    (
        LAYOUT_002, 0,
        "A service whose keys follow the listed order passes.",
        SERVICE_KEYS_IN_ORDER,
        ENVIRONMENT_BEFORE_NETWORKS,
    ),
    (
        LAYOUT_002, 0,
        "A key out of order is reported at its line.",
        SERVICE_KEYS_IN_ORDER,
        ENVIRONMENT_BEFORE_NETWORKS,
    ),
    (
        LAYOUT_002, 0,
        "`restart` before `depends_on` is reported.",
        SERVICE_KEYS_IN_ORDER,
        "restart-before-depends-on",
    ),
    (
        LAYOUT_002, 0,
        "Keys that are absent are skipped.",
        "service-few-keys",
        ENVIRONMENT_BEFORE_NETWORKS,
    ),
    (
        LAYOUT_002, 0,
        "A key not in the list may appear anywhere.",
        "unlisted-key-anywhere",
        ENVIRONMENT_BEFORE_NETWORKS,
    ),
    (
        LAYOUT_002, 0,
        "Every service is judged on its own.",
        "two-services-in-order",
        "second-service-out-of-order",
    ),
]
