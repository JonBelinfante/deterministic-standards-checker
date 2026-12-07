# python-kind: library
async def func(first, second):
    with first:
        async with second:
            pass
