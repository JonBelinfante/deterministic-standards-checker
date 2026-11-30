# python-kind: library
async def func(first, second):
    async with first:
        async with second:
            pass
