# python-kind: library
def func(a):
    """Do a thing.

    Args:
        a: The value.

    Returns:
        The result.
    """

    def inner():
        yield a

    return inner
