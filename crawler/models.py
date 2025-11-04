from datetime import datetime
from pydantic import BaseModel, HttpUrl, Field


class Book(BaseModel):
    name: str
    description: str | None = None
    category: str | None = None
    price_incl_tax: float | None = None
    price_excl_tax: float | None = None
    availability: str | None = None
    num_reviews: int | None = None
    rating: int | None = None
    image_url: HttpUrl | None = None
    source_url: HttpUrl
    crawled_at: datetime
    content_hash: str
    raw_html: str


class ChangeLog(BaseModel):
    book_id: str
    source_url: HttpUrl
    change_type: str  # 'created' | 'updated'
    changed_fields: dict | None = None
    created_at: datetime


