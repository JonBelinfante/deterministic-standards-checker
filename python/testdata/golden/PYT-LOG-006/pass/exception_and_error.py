# python-kind: library
def func(logger):
    try:
        pass
    except ValueError:
        logger.error('x')
        logger.exception('y')
