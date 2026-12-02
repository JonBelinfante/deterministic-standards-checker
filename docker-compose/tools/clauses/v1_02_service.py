# python-kind: library
"""Clauses for the SERVICE rules.

Version 1 clauses: SERVICE (see v1_01_struct.py for the format).
"""

__all__ = ["CLAUSES"]

SERVICE_001 = "SERVICE-001"
NO_IMAGE_OR_BUILD = "no-image-or-build"
SERVICE_002 = "SERVICE-002"
VALID_NAMES = "valid-names"
SERVICE_003 = "SERVICE-003"
CONTAINER_NAME_WITH_REPLICAS = "container-name-with-replicas"
SERVICE_004 = "SERVICE-004"
RELATIVE_CONTEXT = "relative-context"
SERVICE_005 = "SERVICE-005"
BOTH_DOCKERFILE_AND_INLINE = "both-dockerfile-and-inline"
SERVICE_006 = "SERVICE-006"
LONG_FORM_STARTED = "long-form-started"
HEALTHY_WITHOUT_HEALTHCHECK = "healthy-without-healthcheck"

CLAUSES = [
    (
        SERVICE_001, 0,
        "In a complete file, a service with `image` passes.",
        "image-only",
        NO_IMAGE_OR_BUILD,
    ),
    (
        SERVICE_001, 0,
        "A service with `build` and no `image` passes.",
        "build-only",
        NO_IMAGE_OR_BUILD,
    ),
    (
        SERVICE_001, 0,
        "A service with both passes.",
        "image-and-build",
        NO_IMAGE_OR_BUILD,
    ),
    (
        SERVICE_001, 0,
        "A service with neither is reported.",
        "image-only",
        NO_IMAGE_OR_BUILD,
    ),
    (
        SERVICE_001, 0,
        "A component may leave both to the file it is combined with.",
        "component-without-image",
        NO_IMAGE_OR_BUILD,
    ),
    (
        SERVICE_002, 0,
        "A lowercase name with digits and hyphens passes, including one that "
        "starts with a digit.",
        VALID_NAMES,
        "uppercase-name",
    ),
    (
        SERVICE_002, 0,
        "A capital letter is reported.",
        VALID_NAMES,
        "uppercase-name",
    ),
    (
        SERVICE_002, 0,
        "An underscore is reported.",
        VALID_NAMES,
        "underscore-name",
    ),
    (
        SERVICE_002, 0,
        "A dot is reported.",
        VALID_NAMES,
        "dot-name",
    ),
    (
        SERVICE_002, 0,
        "A name that starts or ends with a hyphen is reported.",
        VALID_NAMES,
        "hyphen-at-the-edge",
    ),
    (
        SERVICE_002, 0,
        "A name of 63 characters passes; 64 is reported.",
        "name-of-63-characters",
        "name-of-64-characters",
    ),
    (
        SERVICE_002, 0,
        "A name written as a quoted or non-string key (a number, `yes`) is "
        "judged by its text.",
        VALID_NAMES,
        "boolean-looking-name",
    ),
    (
        SERVICE_003, 0,
        "A `container_name` with no replicas passes.",
        "container-name-no-replicas",
        CONTAINER_NAME_WITH_REPLICAS,
    ),
    (
        SERVICE_003, 0,
        "A `container_name` with `deploy.replicas` greater than 1 is "
        "reported.",
        "container-name-replicas-one",
        CONTAINER_NAME_WITH_REPLICAS,
    ),
    (
        SERVICE_003, 0,
        "`deploy.replicas: 1` with a `container_name` passes.",
        "container-name-replicas-one",
        CONTAINER_NAME_WITH_REPLICAS,
    ),
    (
        SERVICE_003, 0,
        "Many replicas with no `container_name` pass.",
        "replicas-no-container-name",
        CONTAINER_NAME_WITH_REPLICAS,
    ),
    (
        SERVICE_003, 0,
        "A `container_name` that does not start with a letter or digit, or "
        "has a character other than letters, digits, `_`, `.` and `-`, is "
        "reported.",
        "container-name-no-replicas",
        "container-name-bad-characters",
    ),
    (
        SERVICE_004, 0,
        "A relative `build.context` passes.",
        RELATIVE_CONTEXT,
        "absolute-context",
    ),
    (
        SERVICE_004, 0,
        "An absolute `build.context` is reported.",
        RELATIVE_CONTEXT,
        "absolute-context",
    ),
    (
        SERVICE_004, 0,
        "The short form `build: ./app` is judged the same way.",
        "short-form-relative",
        "short-form-absolute",
    ),
    (
        SERVICE_004, 0,
        "A `~` path is reported.",
        RELATIVE_CONTEXT,
        "home-context",
    ),
    (
        SERVICE_005, 0,
        "A build with `dockerfile` alone passes.",
        "dockerfile-only",
        BOTH_DOCKERFILE_AND_INLINE,
    ),
    (
        SERVICE_005, 0,
        "A build with `dockerfile_inline` alone passes.",
        "inline-only",
        BOTH_DOCKERFILE_AND_INLINE,
    ),
    (
        SERVICE_005, 0,
        "A build with both is reported.",
        "dockerfile-only",
        BOTH_DOCKERFILE_AND_INLINE,
    ),
    (
        SERVICE_006, 0,
        "A long-form `depends_on` with a legal condition passes.",
        LONG_FORM_STARTED,
        "short-list-form",
    ),
    (
        SERVICE_006, 0,
        "The short list form is reported.",
        LONG_FORM_STARTED,
        "short-list-form",
    ),
    (
        SERVICE_006, 0,
        "Each of `service_started`, `service_healthy` and "
        "`service_completed_successfully` passes.",
        "all-three-conditions",
        "condition-started",
    ),
    (
        SERVICE_006, 0,
        "Any other condition value is reported.",
        "all-three-conditions",
        "condition-started",
    ),
    (
        SERVICE_006, 0,
        "An entry with no `condition` is reported.",
        LONG_FORM_STARTED,
        "entry-without-condition",
    ),
    (
        SERVICE_006, 0,
        "A `service_healthy` dependency defined in the same file with a "
        "`healthcheck` passes.",
        "healthy-with-healthcheck",
        HEALTHY_WITHOUT_HEALTHCHECK,
    ),
    (
        SERVICE_006, 0,
        "A `service_healthy` dependency defined in the same file with no "
        "`healthcheck` is reported.",
        "healthy-with-healthcheck",
        HEALTHY_WITHOUT_HEALTHCHECK,
    ),
    (
        SERVICE_006, 0,
        "A `service_healthy` dependency not defined in this file is not "
        "judged for a healthcheck.",
        "healthy-defined-elsewhere",
        HEALTHY_WITHOUT_HEALTHCHECK,
    ),
]
