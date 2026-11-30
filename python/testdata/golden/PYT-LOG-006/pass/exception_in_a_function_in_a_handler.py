# python-kind: library
def func(logger):
    try:
        pass
    except ValueError:
        def inner():
            logger.exception('x')
