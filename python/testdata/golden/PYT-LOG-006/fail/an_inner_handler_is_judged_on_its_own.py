# python-kind: library
def func(logger):
    try:
        pass
    except ValueError:
        logger.exception('x')
        try:
            pass
        except KeyError:
            logger.error('y')
