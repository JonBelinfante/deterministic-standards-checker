"""What a FROM reference names, and whether it is pinned (design 4.4; standard, definitions "Pinned base image")."""
import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

_VARIABLE = re.compile(r"\$(?:\{([A-Za-z_][A-Za-z0-9_]*)(?::?-([^}]*))?\}|([A-Za-z_][A-Za-z0-9_]*))")
_VERSION = re.compile(r"\d+\.\d+|\d{8}")


@dataclass(frozen=True)
class Reference:
    text: str
    registry: Optional[str]
    name: str
    tag: Optional[str]
    digest: Optional[str]


def resolve(text: str, defaults: Dict[str, Optional[str]]) -> Tuple[str, bool]:
    """Expand `$NAME`, `${NAME}` and `${NAME:-default}` with the defaults of the global ARGs. A name that has no default
    is left as written. Returns (text, True when nothing was left unresolved)."""
    complete = True

    def replace(match: "re.Match[str]") -> str:
        nonlocal complete
        name = match.group(1) or match.group(3)
        fallback = match.group(2)
        value = defaults.get(name)
        if value is None:
            if fallback is not None:
                return fallback
            complete = False
            return match.group(0)
        return value

    return _VARIABLE.sub(replace, text), complete


def variables(text: str) -> List[Tuple[str, bool]]:
    """The variables a reference uses, as (name, has a `:-` or `-` fallback), in the order written."""
    return [(match.group(1) or match.group(3), match.group(2) is not None) for match in _VARIABLE.finditer(text)]


def parse(text: str) -> Reference:
    rest, _, digest = text.partition("@")
    first, slash, remainder = rest.partition("/")
    registry = None
    if slash and ("." in first or ":" in first or first == "localhost"):
        registry, rest = first, remainder
    if ":" in rest.rsplit("/", 1)[-1]:
        name, _, tag = rest.rpartition(":")
        return Reference(text, registry, name, tag, digest or None)
    return Reference(text, registry, rest, None, digest or None)


def is_pinned(reference: Reference) -> bool:
    """A digest, or a tag with a version of at least major.minor or a date stamp. `latest`, no tag and channel tags are not."""
    if reference.digest:
        return True
    return reference.tag is not None and _VERSION.search(reference.tag) is not None
