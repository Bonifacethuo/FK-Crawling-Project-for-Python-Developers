from fastapi import FastAPI
from utils.logger import get_logger
from .routes import books, changes


logger = get_logger(__name__)

app = FastAPI(title='Books Crawler API', version='1.0.0')

app.include_router(books.router)
app.include_router(changes.router)


@app.get('/')
async def root():
    return {'status': 'ok'}


