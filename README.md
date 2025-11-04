## Web Crawling + Change Detection + FastAPI Server

This project crawls `https://books.toscrape.com` asynchronously, stores book data in MongoDB, detects daily changes, and exposes a secure FastAPI REST API with authentication and rate limiting.

### Features
- Async crawler using `aiohttp` and `motor`
- Robust parsing with retries and failure resume
- MongoDB storage with deduplication via content hash
- Daily scheduler (APScheduler) to detect new/changed books
- Change logs collection and daily report (JSON/CSV)
- FastAPI with API key auth, rate limiting, filtering, and pagination
- Docker Compose for MongoDB, API, and scheduler services
- Tests with `pytest`

### Project Structure

```
book_crawler_project/
├── crawler/
│   ├── main_crawler.py
│   ├── parser.py
│   ├── models.py
│   ├── storage.py
│   └── utils.py
├── scheduler/
│   ├── job_runner.py
│   ├── change_detector.py
│   ├── reporter.py
├── api/
│   ├── main.py
│   ├── routes/
│   │   ├── books.py
│   │   ├── changes.py
│   ├── auth.py
├── utils/
│   ├── config.py
│   ├── logger.py
│   └── email_alerts.py
├── tests/
│   ├── test_crawler.py
│   ├── test_api.py
│   ├── test_scheduler.py
├── requirements.txt
├── README.md
├── .env.example
└── docker-compose.yml
```

### Quick Start (Local)
1. Copy `.env.example` to `.env` and edit values.
2. Install Python 3.11+.
3. Create a venv and install requirements:
   ```bash
   python -m venv .venv
   . .venv/Scripts/activate  # Windows PowerShell may use . .venv/Scripts/Activate.ps1
   pip install -r requirements.txt
   ```
4. Start MongoDB (Docker recommended):
   ```bash
   docker compose up -d mongo
   ```
5. Run the crawler once:
   ```bash
   python -m crawler.main_crawler
   ```
6. Start the API:
   ```bash
   uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
   ```
7. Scheduler (runs daily):
   ```bash
   python -m scheduler.job_runner
   ```

### Example .env
If `.env.example` is not present in your workspace, create a file named `.env` with the following content:
```bash
MONGODB_URI=mongodb://mongo:27017
MONGODB_DB_NAME=books_db

API_HOST=0.0.0.0
API_PORT=8000
API_KEYS=dev-key-1,dev-key-2
RATE_LIMIT_PER_HOUR=100

CRAWL_BASE_URL=https://books.toscrape.com
CRAWLER_CONCURRENCY=10
CRAWLER_RETRIES=3
CRAWLER_TIMEOUT_SECONDS=20

SCHEDULE_CRON=0 3 * * *

EMAIL_ENABLED=false
EMAIL_FROM=alerts@example.com
EMAIL_TO=owner@example.com
SMTP_HOST=localhost
SMTP_PORT=1025
SMTP_USERNAME=
SMTP_PASSWORD=
SMTP_USE_TLS=false
```

### With Docker Compose (API + Scheduler + Mongo)
```bash
docker compose up --build
```

Services:
- API at `http://localhost:8000/docs`
- Scheduler runs continuously and triggers daily jobs
- MongoDB at `mongodb://localhost:27017`

### Configuration
Environment variables are loaded from `.env` via `pydantic-settings`.

Key variables:
- `MONGODB_URI`, `MONGODB_DB_NAME`
- `API_KEYS` (comma-separated)
- `RATE_LIMIT_PER_HOUR`
- `CRAWLER_CONCURRENCY`, `CRAWLER_RETRIES`, `CRAWL_BASE_URL`
- `EMAIL_ENABLED`, `EMAIL_FROM`, `EMAIL_TO`, SMTP settings

### Authentication & Rate Limiting
- Provide API key via `X-API-Key` header
- Rate limited per key (default 100 req/hour)

### Python and Dependencies
- Python: 3.11+
- Dependencies are pinned in `requirements.txt` (key ones: FastAPI, aiohttp, motor, APScheduler, tenacity, pydantic, httpx, pytest)

### Testing
```bash
pytest -q
```

### API Testing (Swagger / Postman)
- Swagger UI is available at `/docs` once the API is running.
- A Postman collection is included at `postman/BooksCrawler.postman_collection.json`.

### Sample MongoDB Document Structure
Books (`books` collection):
```json
{
  "_id": "65f...",
  "name": "A Light in the Attic",
  "description": "Book description...",
  "category": "Poetry",
  "price_incl_tax": 51.77,
  "price_excl_tax": 51.77,
  "availability": "In stock (22 available)",
  "num_reviews": 0,
  "rating": 3,
  "image_url": "https://books.toscrape.com/media/cache/xx.jpg",
  "source_url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
  "crawled_at": "2025-11-04T03:00:00Z",
  "content_hash": "b8b1...",
  "raw_html": "<html>..." 
}
```

Change logs (`change_logs` collection):
```json
{
  "_id": "66a...",
  "book_id": "65f...",
  "source_url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
  "change_type": "updated",
  "changed_fields": {
    "price_incl_tax": {"old": 51.77, "new": 49.99},
    "availability": {"old": "In stock (22 available)", "new": "In stock (17 available)"}
  },
  "created_at": "2025-11-05T03:00:00Z"
}
```

### Example Logs (Crawl and Scheduler)
```
2025-11-04 03:00:01 | INFO | crawler.main_crawler | Discovered 1000 product URLs
2025-11-04 03:02:15 | INFO | crawler.main_crawler | Crawl completed. Created: 1000, Updated: 0, Unchanged: 0, Errors: 0
2025-11-05 03:00:01 | INFO | scheduler.job_runner | Daily scheduler job started
2025-11-05 03:01:22 | INFO | scheduler.change_detector | Change detection result: {'created': 2, 'updated': 5, 'errors': 0, 'total_urls': 1000}
2025-11-05 03:01:23 | INFO | scheduler.reporter | Daily report generated: reports/changes_2025-11-05.json
```

### Notes
- This is production-ready starter code. You may harden rate limit persistence (e.g., Redis) and email delivery (e.g., proper SMTP creds) for production.


