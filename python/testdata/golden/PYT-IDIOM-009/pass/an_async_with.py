# python-kind: library
async def func(name):
    async with open(name, encoding='utf-8') as handle:
        return handle
