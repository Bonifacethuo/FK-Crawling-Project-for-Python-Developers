import asyncio
from urllib.parse import urljoin
from datetime import datetime

from utils.config import settings
from utils.logger import get_logger
from .utils import HttpClient
from .parser import parse_product_page
from .storage import MongoStorage


logger = get_logger(__name__)


async def extract_product_links(html: str, base_url: str) -> list[str]:
    # Lightweight parse to get product links on a catalogue page
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, 'html.parser')
    links = []
    for a in soup.select('article.product_pod h3 a'):
        href = a.get('href')
        if href:
            links.append(urljoin(base_url, href))
    return links


async def find_next_page(html: str, current_url: str) -> str | None:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, 'html.parser')
    next_link = soup.select_one('li.next a')
    if not next_link or not next_link.get('href'):
        return None
    return urljoin(current_url, next_link['href'])


async def crawl_all_products() -> None:
    storage = MongoStorage()
    await storage.connect()
    base = settings.crawl_base_url
    start = urljoin(base, '/catalogue/page-1.html')

    gathered_urls: list[str] = []
    async with HttpClient() as http:
        page_url = start
        visited = set()
        # Gather catalogue pages by following pagination
        while page_url and page_url not in visited:
            visited.add(page_url)
            try:
                html = await http.get_text(page_url)
            except Exception as exc:
                logger.exception('Failed to fetch page %s: %s', page_url, exc)
                break
            links = await extract_product_links(html, base)
            gathered_urls.extend(links)
            page_url = await find_next_page(html, page_url)

        # Fallback: also include index page product links
        try:
            index_html = await http.get_text(base)
            gathered_urls.extend(await extract_product_links(index_html, base))
        except Exception:
            pass

        # Deduplicate
        product_urls = list(dict.fromkeys(gathered_urls))
        logger.info('Discovered %d product URLs', len(product_urls))

        async def process(url: str):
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
                return change
            except Exception as exc:
                logger.exception('Failed to process %s: %s', url, exc)
                return 'error'

        tasks = [process(u) for u in product_urls]
        results = await asyncio.gather(*tasks)
        logger.info('Crawl completed. Created: %d, Updated: %d, Unchanged: %d, Errors: %d',
                    sum(1 for r in results if r == 'created'),
                    sum(1 for r in results if r == 'updated'),
                    sum(1 for r in results if r == 'unchanged'),
                    sum(1 for r in results if r == 'error'))

    await storage.close()


def main() -> None:
    asyncio.run(crawl_all_products())


if __name__ == '__main__':
    main()


