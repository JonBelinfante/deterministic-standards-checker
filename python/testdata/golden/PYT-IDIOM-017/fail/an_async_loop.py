# python-kind: library
async def func(handle):
    async for line in handle.readlines():
        print(line)
