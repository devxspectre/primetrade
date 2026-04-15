import json
from typing import Any, Optional
import redis.asyncio as redis
from config import get_settings


class RedisService:
    _instance: Optional["RedisService"] = None
    _client: Optional[redis.Redis] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    async def connect(self):
        if self._client is None:
            settings = get_settings()
            self._client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD,
                decode_responses=True,
            )

    async def disconnect(self):
        if self._client:
            await self._client.close()
            self._client = None

    async def get(self, key: str) -> Optional[Any]:
        if not self._client:
            return None
        value = await self._client.get(key)
        if value:
            return json.loads(value)
        return None

    async def set(self, key: str, value: Any, expire: int = 300):
        if self._client:
            await self._client.set(key, json.dumps(value), ex=expire)

    async def delete(self, key: str):
        if self._client:
            await self._client.delete(key)

    async def delete_pattern(self, pattern: str):
        if self._client:
            keys = await self._client.keys(pattern)
            if keys:
                await self._client.delete(*keys)

    async def exists(self, key: str) -> bool:
        if not self._client:
            return False
        return await self._client.exists(key) > 0


redis_service = RedisService()
