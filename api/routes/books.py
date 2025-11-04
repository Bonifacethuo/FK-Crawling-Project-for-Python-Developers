from fastapi import APIRouter, Depends, Query
from typing import Any
from motor.motor_asyncio import AsyncIOMotorClient

from utils.config import settings
from api.auth import rate_limiter


router = APIRouter(prefix='/books', tags=['books'], dependencies=[Depends(rate_limiter)])


def get_db() -> AsyncIOMotorClient:
    return AsyncIOMotorClient(settings.mongodb_uri)


@router.get('')
async def list_books(
    category: str | None = None,
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    rating: int | None = Query(None, ge=1, le=5),
    sort_by: str | None = Query(None, pattern='^(rating|price|reviews)$'),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    client = get_db()
    db = client[settings.mongodb_db_name]
    query: dict[str, Any] = {}
    if category:
        query['category'] = category
    if rating is not None:
        query['rating'] = rating
    # Price: we will use price_incl_tax
    price_filter: dict[str, Any] = {}
    if min_price is not None:
        price_filter['$gte'] = min_price
    if max_price is not None:
        price_filter['$lte'] = max_price
    if price_filter:
        query['price_incl_tax'] = price_filter

    sort = None
    if sort_by == 'rating':
        sort = [('rating', -1)]
    elif sort_by == 'price':
        sort = [('price_incl_tax', 1)]
    elif sort_by == 'reviews':
        sort = [('num_reviews', -1)]

    skip = (page - 1) * page_size
    cursor = db['books'].find(query)
    if sort:
        cursor = cursor.sort(sort)
    total = await db['books'].count_documents(query)
    docs = [
        {**d, '_id': str(d['_id'])}
        async for d in cursor.skip(skip).limit(page_size)
    ]
    client.close()
    return {'total': total, 'page': page, 'page_size': page_size, 'items': docs}


@router.get('/{book_id}')
async def get_book(book_id: str):
    from bson import ObjectId
    client = get_db()
    db = client[settings.mongodb_db_name]
    doc = await db['books'].find_one({'_id': ObjectId(book_id)})
    client.close()
    if not doc:
        return {'detail': 'Not found'}
    doc['_id'] = str(doc['_id'])
    return doc


