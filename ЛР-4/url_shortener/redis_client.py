from redis.asyncio import Redis


class RedisClient:
    def __init__(self, url):
        self.client = Redis.from_url(url, decode_responses=True)

    async def get(self, key):
        return await self.client.get(key)

    async def set_if_absent(self, key, value):
        return bool(await self.client.set(key, value, nx=True))

    async def close(self):
        await self.client.aclose()
