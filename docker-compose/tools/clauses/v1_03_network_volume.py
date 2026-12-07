# python-kind: library
"""Clauses for the NETWORK and VOLUME rules.

Version 1 clauses: NETWORK and VOLUME.
"""

__all__ = ["CLAUSES"]

NETWORK_001 = "NETWORK-001"
NETWORK_UNDEFINED = "network-undefined"
NETWORK_002 = "NETWORK-002"
NETWORK_NAMES_VALID = "network-names-valid"
NETWORK_003 = "NETWORK-003"
NETWORK_LABEL_RESERVED = "network-label-reserved"
VOLUME_001 = "VOLUME-001"
VOLUME_UNDEFINED = "volume-undefined"
VOLUME_004 = "VOLUME-004"
EXTERNAL_NAME_ONLY = "external-name-only"
EXTERNAL_WITH_DRIVER = "external-with-driver"
VOLUME_005 = "VOLUME-005"
BIND_DOT_SLASH = "bind-dot-slash"
BIND_ABSOLUTE = "bind-absolute"

CLAUSES = [
    (
        NETWORK_001, 0,
        "In a complete file, a service network defined at the top level "
        "passes.",
        "network-defined",
        NETWORK_UNDEFINED,
    ),
    (
        NETWORK_001, 0,
        "A service network that is not defined is reported (list and mapping "
        "forms).",
        "network-defined",
        NETWORK_UNDEFINED,
    ),
    (
        NETWORK_001, 0,
        "A network marked `external: true` passes.",
        "network-external",
        NETWORK_UNDEFINED,
    ),
    (
        NETWORK_001, 0,
        "A component may refer to a network another file defines.",
        "component-network-elsewhere",
        NETWORK_UNDEFINED,
    ),
    (
        NETWORK_001, 0,
        "A network with aliases in the mapping form is judged the same way.",
        "network-with-aliases",
        "network-aliases-undefined",
    ),
    (
        NETWORK_002, 0,
        "Network names that are DNS label names pass.",
        NETWORK_NAMES_VALID,
        "network-uppercase",
    ),
    (
        NETWORK_002, 0,
        "A capital letter, underscore or dot in a top-level network name is "
        "reported.",
        NETWORK_NAMES_VALID,
        "network-underscore",
    ),
    (
        NETWORK_002, 0,
        "A name of 64 characters is reported.",
        NETWORK_NAMES_VALID,
        "network-name-64",
    ),
    (
        NETWORK_003, 0,
        "A network label outside the reserved prefix passes.",
        "network-label-own",
        NETWORK_LABEL_RESERVED,
    ),
    (
        NETWORK_003, 0,
        "A network label starting `com.docker.compose.` is reported, in map "
        "and list form.",
        "network-label-own",
        NETWORK_LABEL_RESERVED,
    ),
    (
        NETWORK_003, 0,
        "`com.docker.composer.x` is not the reserved prefix.",
        "network-label-lookalike",
        NETWORK_LABEL_RESERVED,
    ),
    (
        VOLUME_001, 0,
        "In a complete file, a named volume defined at the top level passes.",
        "volume-defined",
        VOLUME_UNDEFINED,
    ),
    (
        VOLUME_001, 0,
        "A named volume that is not defined is reported (short and long "
        "syntax).",
        "volume-defined",
        VOLUME_UNDEFINED,
    ),
    (
        VOLUME_001, 0,
        "A volume marked `external: true` passes.",
        "volume-external",
        VOLUME_UNDEFINED,
    ),
    (
        VOLUME_001, 0,
        "A bind mount is not a named volume and is not reported by this rule.",
        "bind-mount-only",
        VOLUME_UNDEFINED,
    ),
    (
        VOLUME_001, 0,
        "A component may refer to a volume another file defines.",
        "component-volume-elsewhere",
        VOLUME_UNDEFINED,
    ),
    (
        "VOLUME-002", 0,
        "Volume names that are DNS label names pass.",
        "volume-names-valid",
        "volume-underscore",
    ),
    (
        "VOLUME-002", 0,
        "A capital letter, underscore or dot in a top-level volume name is "
        "reported.",
        "volume-names-valid",
        "volume-uppercase",
    ),
    (
        "VOLUME-003", 0,
        "A volume label outside the reserved prefix passes.",
        "volume-label-own",
        "volume-label-reserved",
    ),
    (
        "VOLUME-003", 0,
        "A volume label starting `com.docker.compose.` is reported.",
        "volume-label-own",
        "volume-label-reserved",
    ),
    (
        VOLUME_004, 0,
        "An external volume with only `external` and `name` passes.",
        EXTERNAL_NAME_ONLY,
        EXTERNAL_WITH_DRIVER,
    ),
    (
        VOLUME_004, 0,
        "An external volume with `driver` is reported.",
        EXTERNAL_NAME_ONLY,
        EXTERNAL_WITH_DRIVER,
    ),
    (
        VOLUME_004, 0,
        "An external volume with `driver_opts` is reported.",
        EXTERNAL_NAME_ONLY,
        "external-with-driver-opts",
    ),
    (
        VOLUME_004, 0,
        "An external volume with `labels` is reported.",
        EXTERNAL_NAME_ONLY,
        "external-with-labels",
    ),
    (
        VOLUME_004, 0,
        "A volume that is not external may carry `driver`.",
        "internal-with-driver",
        EXTERNAL_WITH_DRIVER,
    ),
    (
        VOLUME_005, 0,
        "A source starting `./` passes.",
        BIND_DOT_SLASH,
        BIND_ABSOLUTE,
    ),
    (
        VOLUME_005, 0,
        "A source starting `../` passes.",
        "bind-dot-dot-slash",
        BIND_ABSOLUTE,
    ),
    (
        VOLUME_005, 0,
        "A source starting `/` is reported.",
        BIND_DOT_SLASH,
        BIND_ABSOLUTE,
    ),
    (
        VOLUME_005, 0,
        "A source starting `~` is reported.",
        BIND_DOT_SLASH,
        "bind-home",
    ),
    (
        VOLUME_005, 0,
        "A source that is a bare `.` (not `./`) is reported.",
        BIND_DOT_SLASH,
        "bind-bare-dot",
    ),
    (
        VOLUME_005, 0,
        "A long-syntax `type: bind` mount is judged by its `source`.",
        "long-bind-relative",
        "long-bind-absolute",
    ),
    (
        VOLUME_005, 0,
        "A named volume is not a bind mount: the rule is not applicable.",
        "named-volume-only",
        BIND_ABSOLUTE,
    ),
]
