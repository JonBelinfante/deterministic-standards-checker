# python-kind: library
import logging

logger = logging.getLogger(__name__)


def func(a):
    logger.info('x %s', a)
