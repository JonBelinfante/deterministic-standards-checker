# python-kind: library
def outer():
    async def inner():
        return 1

    return inner
