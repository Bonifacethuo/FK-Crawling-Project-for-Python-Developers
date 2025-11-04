import asyncio
from datetime import datetime
from urllib.parse import urljoin

from utils.config import settings
from utils.logger import get_logger
from crawler.utils import HttpClient
from crawler.parser import parse_product_page
from crawler.storage import MongoStorage


logger = get_logger(__name__)


async def discover_product_urls() -> list[str]:
    base = settings.crawl_base_url
    start = urljoin(base, '/catalogue/page-1.html')
    urls: list[str] = []
    async with HttpClient() as http:
        page_url = start
        visited = set()
        from bs4 import BeautifulSoup
        while page_url and page_url not in visited:
            visited.add(page_url)
            try:
                html = await http.get_text(page_url)
            except Exception as exc:
                logger.exception('Pagination fetch failed: %s', exc)
                break
            soup = BeautifulSoup(html, 'html.parser')
            for a in soup.select('article.product_pod h3 a'):
                href = a.get('href')
                if href:
                    urls.append(urljoin(base, href))
            next_link = soup.select_one('li.next a')
            page_url = urljoin(page_url, next_link['href']) if next_link and next_link.get('href') else None
    return list(dict.fromkeys(urls))


async def run_change_detection() -> dict:
    storage = MongoStorage()
    await storage.connect()
    base = settings.crawl_base_url
    urls = await discover_product_urls()
    created = updated = errors = 0
    async with HttpClient() as http:
        async def process(url: str):
            nonlocal created, updated, errors
            try:
                html = await http.get_text(url)
                parsed = parse_product_page(html, url, base)
                parsed['crawled_at'] = datetime.utcnow()
                saved = await storage.upsert_book(parsed)
                change = saved.get('_change')
                if change in {'created', 'updated'}:
                    await storage.log_change({
                        'book_id': saved['_id'],
                        'source_url': saved['source_url'],
                        'change_type': change,
                        'changed_fields': saved.get('_changed_fields'),
                        'created_at': datetime.utcnow(),
                    })
                if change == 'created':
                    created += 1
                elif change == 'updated':
                    updated += 1
            except Exception as exc:
                logger.exception('Change detection error for %s: %s', url, exc)
                errors += 1

        await asyncio.gather(*(process(u) for u in urls))

    await storage.close()
    return {'created': created, 'updated': updated, 'errors': errors, 'total_urls': len(urls)}


