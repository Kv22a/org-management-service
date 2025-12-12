from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from .config import get_settings

settings = get_settings()

_client = AsyncIOMotorClient(settings.mongodb_uri)
_master_db = _client[settings.master_db_name]


async def get_master_db() -> AsyncIOMotorDatabase:
    return _master_db


async def get_client() -> AsyncIOMotorClient:
    return _client
