# python-kind: library
def func(logger):
    try:
        logger.exception('x')
    except ValueError:
        pass
