import hashlib


class NoFreeCode(Exception):
    pass


class LinkRepository:
    def __init__(self, storage, max_attempts=100):
        self.storage = storage
        self.max_attempts = max_attempts

    async def create(self, url):
        prefix = hashlib.sha256(url.encode('utf-8')).hexdigest()[:6]
        for attempt in range(self.max_attempts):
            code = prefix if attempt == 0 else f'{prefix}-{attempt}'
            key = f'link:{code}'
            if await self.storage.set_if_absent(key, url):
                return code
            if await self.storage.get(key) == url:
                return code
        raise NoFreeCode('Не удалось подобрать свободный код')

    async def find(self, code):
        return await self.storage.get(f'link:{code}')
