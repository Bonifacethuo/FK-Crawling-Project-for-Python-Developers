from typing import Any, Dict, Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from datetime import datetime
import hashlib

from utils.config import settings
from utils.logger import get_logger


logger = get_logger(__name__)


class MongoStorage:
    def __init__(self) -> None:
        self._client: Optional[AsyncIOMotorClient] = None
        self._db: Optional[AsyncIOMotorDatabase] = None

    async def connect(self) -> None:
        if self._client:
            return
        self._client = AsyncIOMotorClient(settings.mongodb_uri)
        self._db = self._client[settings.mongodb_db_name]
        await self._ensure_indexes()

    async def close(self) -> None:
        if self._client:
            self._client.close()
            self._client = None
            self._db = None

    @property
    def db(self) -> AsyncIOMotorDatabase:
        assert self._db is not None, 'Database not connected'
        return self._db

    async def _ensure_indexes(self) -> None:
        books = self.db['books']
        changes = self.db['change_logs']
        await books.create_index('source_url', unique=True)
        await books.create_index('content_hash')
        await books.create_index('category')
        await books.create_index('rating')
        await changes.create_index('book_id')
        await changes.create_index('created_at')

    @staticmethod
    def compute_hash(raw_html: str) -> str:
        return hashlib.sha256(raw_html.encode('utf-8')).hexdigest()

    async def upsert_book(self, parsed: Dict[str, Any]) -> Dict[str, Any]:
        # `parsed` includes raw_html and fields
        parsed = dict(parsed)
        parsed.setdefault('crawled_at', datetime.utcnow())
        parsed['content_hash'] = self.compute_hash(parsed['raw_html'])

        books = self.db['books']
        existing = await books.find_one({'source_url': parsed['source_url']})
        if not existing:
            result = await books.insert_one(parsed)
            return {**parsed, '_id': str(result.inserted_id), '_change': 'created'}

        if existing.get('content_hash') != parsed['content_hash']:
            changed_fields = {}
            for key, value in parsed.items():
                if key in {'raw_html', 'crawled_at', 'content_hash'}:
                    continue
                if existing.get(key) != value:
                    changed_fields[key] = {'old': existing.get(key), 'new': value}
            await books.update_one({'_id': existing['_id']}, {'$set': parsed})
            return {**parsed, '_id': str(existing['_id']), '_change': 'updated', '_changed_fields': changed_fields}

        return {**existing, '_id': str(existing['_id']), '_change': 'unchanged'}

    async def log_change(self, change: Dict[str, Any]) -> None:
        changes = self.db['change_logs']
        await changes.insert_one(change)


