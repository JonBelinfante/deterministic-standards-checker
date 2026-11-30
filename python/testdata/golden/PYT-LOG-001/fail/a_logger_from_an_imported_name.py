# python-kind: library
from logging import getLogger

logger = getLogger(__name__)


def func(a):
    logger.info('x')
