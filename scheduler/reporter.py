from datetime import datetime
import json
import csv
from pathlib import Path
from motor.motor_asyncio import AsyncIOMotorClient
from utils.config import settings


async def generate_daily_report(fmt: str = 'json') -> str:
    client = AsyncIOMotorClient(settings.mongodb_uri)
    db = client[settings.mongodb_db_name]
    since = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    cursor = db['change_logs'].find({'created_at': {'$gte': since}})
    items = [{**d, '_id': str(d['_id'])} async for d in cursor]
    client.close()

    reports_dir = Path('reports')
    reports_dir.mkdir(exist_ok=True)
    ts = datetime.utcnow().strftime('%Y-%m-%d')
    if fmt == 'csv':
        path = reports_dir / f'changes_{ts}.csv'
        with path.open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['_id', 'book_id', 'source_url', 'change_type', 'created_at'])
            writer.writeheader()
            for it in items:
                writer.writerow({k: it.get(k) for k in writer.fieldnames})
    else:
        path = reports_dir / f'changes_{ts}.json'
        with path.open('w', encoding='utf-8') as f:
            json.dump(items, f, ensure_ascii=False, indent=2, default=str)
    return str(path)


