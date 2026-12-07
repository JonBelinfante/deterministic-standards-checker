# python-kind: library
"""A sample that breaks PYT-LOG-006."""

__all__ = ["func"]

def func(logger: object) -> None:
    """Do the sample.

    Args:
        logger: The logger.
    """
    try:
        pass
    except ValueError:
        logger.exception("x")
        try:
            pass
        except KeyError:
            logger.error("y")
