import asyncio
from aiohttp import ClientSession, ClientTimeout
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from utils.config import settings
from utils.logger import get_logger


logger = get_logger(__name__)


class HttpClient:
    def __init__(self) -> None:
        self.session: ClientSession | None = None

    async def __aenter__(self) -> 'HttpClient':
        timeout = ClientTimeout(total=settings.crawler_timeout_seconds)
        self.session = ClientSession(timeout=timeout, headers={'User-Agent': 'books-crawler/1.0'})
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if self.session:
            await self.session.close()

    @retry(reraise=True, stop=stop_after_attempt(lambda: settings.crawler_retries), wait=wait_exponential(multiplier=1, min=1, max=10), retry=retry_if_exception_type(Exception))
    async def get_text(self, url: str) -> str:
        assert self.session is not None
        async with self.session.get(url) as resp:
            resp.raise_for_status()
            return await resp.text()

    async def gather_with_concurrency(self, n: int, tasks: list[asyncio.Task]):
        semaphore = asyncio.Semaphore(n)

        async def sem_task(coro):
            async with semaphore:
                return await coro

        return await asyncio.gather(*(sem_task(t) for t in tasks), return_exceptions=True)


