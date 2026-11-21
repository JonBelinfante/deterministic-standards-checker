"""Version 1 clauses: LAYOUT (see v1_01_struct.py for the format)."""
CLAUSES = [
    ("LAYOUT-001", 0, "Sections in the order services, networks, volumes, configs, secrets pass.", "sections-in-order", "networks-before-services"),
    ("LAYOUT-001", 0, "A section out of order is reported at its line.", "sections-in-order", "networks-before-services"),
    ("LAYOUT-001", 0, "Sections that are absent are skipped: `services` then `secrets` passes.", "sections-skipping-some", "secrets-before-volumes"),
    ("LAYOUT-001", 0, "Keys starting `x-` before `services` pass; after `services` they are reported.", "extension-key-first", "extension-key-last"),
    ("LAYOUT-001", 0, "A component is judged the same way.", "component-in-order", "component-out-of-order"),
    ("LAYOUT-002", 0, "A service whose keys follow the listed order passes.", "service-keys-in-order", "environment-before-networks"),
    ("LAYOUT-002", 0, "A key out of order is reported at its line.", "service-keys-in-order", "environment-before-networks"),
    ("LAYOUT-002", 0, "`restart` before `depends_on` is reported.", "service-keys-in-order", "restart-before-depends-on"),
    ("LAYOUT-002", 0, "Keys that are absent are skipped.", "service-few-keys", "environment-before-networks"),
    ("LAYOUT-002", 0, "A key not in the list may appear anywhere.", "unlisted-key-anywhere", "environment-before-networks"),
    ("LAYOUT-002", 0, "Every service is judged on its own.", "two-services-in-order", "second-service-out-of-order"),
]
