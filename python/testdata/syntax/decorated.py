# python-kind: script
"""A script with decorators, a class and the guard."""
import functools
import sys


def logged(function):
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        print("call", function.__name__, file=sys.stderr)
        return function(*args, **kwargs)

    return wrapper


@logged
@functools.cache
def square(n: int) -> int:
    return n * n


class Counter:
    count = 0

    @property
    def doubled(self) -> int:
        return self.count * 2

    @staticmethod
    def make() -> "Counter":
        return Counter()

    @classmethod
    def twice(cls) -> "Counter":
        return cls()


def main() -> int:
    global_value = [square(i) for i in range(4)]
    print(global_value, Counter.make().doubled)
    return 0


if __name__ == "__main__":
    sys.exit(main())
