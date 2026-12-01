# python-kind: script
"""A sample that breaks PYT-LOG-004."""

def func(logger: object, handler: object) -> None:
    """Do the sample.

    Args:
        logger: The logger.
        handler: The handler.
    """
    logger.addHandler(handler)
