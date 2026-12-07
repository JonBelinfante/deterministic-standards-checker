# python-kind: library
"""A sample that breaks PYT-LOG-003."""

__all__ = ["func"]

def func(log: object, first: object) -> None:
    """Do the sample.

    Args:
        log: The log.
        first: The first.
    """
    log.info("a" + "b" + first)
