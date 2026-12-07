# python-kind: library
async def func(items):
    result = []
    async for item in items:
        result.append(item)
    return result
