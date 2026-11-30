# python-kind: library
import logging


def func(a):
    logger = logging.getLogger(__name__)
    logger.info('x')
