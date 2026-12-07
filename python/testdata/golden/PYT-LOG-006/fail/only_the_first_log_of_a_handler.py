# python-kind: library
def func(logger):
    try:
        pass
    except ValueError:
        logger.warning('x')
        logger.error('y')
