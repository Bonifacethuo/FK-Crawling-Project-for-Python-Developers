from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorClient
from utils.config import settings
from api.auth import rate_limiter


router = APIRouter(prefix='/changes', tags=['changes'], dependencies=[Depends(rate_limiter)])


def get_db() -> AsyncIOMotorClient:
    return AsyncIOMotorClient(settings.mongodb_uri)


@router.get('')
async def list_changes(limit: int = Query(50, ge=1, le=500)):
    client = get_db()
    db = client[settings.mongodb_db_name]
    cursor = db['change_logs'].find({}).sort([('created_at', -1)]).limit(limit)
    items = [{**d, '_id': str(d['_id'])} async for d in cursor]
    client.close()
    return {'items': items}


