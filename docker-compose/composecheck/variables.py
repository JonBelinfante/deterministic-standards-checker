"""The environment of a service (F-1, design 4.4): its variables, whichever form they are written in. A shared fact."""
from .definitions import attribute
from .yaml.tree import Mapping, Scalar, Sequence


def environment_entries(service):
    """The environment of a service, in either form: (name, value text or None when no value, node where it is written).
    A non-scalar value gives the empty text, which is a literal."""
    env = attribute(service, "environment")
    out = []
    if isinstance(env, Mapping):
        for key, value in env.entries:
            if isinstance(value, Scalar) and value.style == "empty":
                out.append((key.value, None, key))
            elif isinstance(value, Scalar):
                out.append((key.value, value.value, value))
            else:
                out.append((key.value, "", value))
    elif isinstance(env, Sequence):
        for item in env.items:
            if isinstance(item, Scalar):
                name, separator, value = item.value.partition("=")
                out.append((name, value if separator else None, item))
    return out
