# python-kind: library
import logging

logger: logging.Logger = logging.getLogger(__name__)


def func(a):
    logger.info('x %s', a)
