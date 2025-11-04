from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    # Mongo
    mongodb_uri: str = Field('mongodb://localhost:27017', alias='MONGODB_URI')
    mongodb_db_name: str = Field('books_db', alias='MONGODB_DB_NAME')

    # API
    api_host: str = Field('0.0.0.0', alias='API_HOST')
    api_port: int = Field(8000, alias='API_PORT')
    api_keys: str = Field('dev-key-1,dev-key-2', alias='API_KEYS')
    rate_limit_per_hour: int = Field(100, alias='RATE_LIMIT_PER_HOUR')

    # Crawler
    crawl_base_url: str = Field('https://books.toscrape.com', alias='CRAWL_BASE_URL')
    crawler_concurrency: int = Field(10, alias='CRAWLER_CONCURRENCY')
    crawler_retries: int = Field(3, alias='CRAWLER_RETRIES')
    crawler_timeout_seconds: int = Field(20, alias='CRAWLER_TIMEOUT_SECONDS')

    # Scheduler
    schedule_cron: str = Field('0 3 * * *', alias='SCHEDULE_CRON')

    # Email
    email_enabled: bool = Field(False, alias='EMAIL_ENABLED')
    email_from: str = Field('alerts@example.com', alias='EMAIL_FROM')
    email_to: str = Field('owner@example.com', alias='EMAIL_TO')
    smtp_host: str = Field('localhost', alias='SMTP_HOST')
    smtp_port: int = Field(1025, alias='SMTP_PORT')
    smtp_username: str | None = Field(None, alias='SMTP_USERNAME')
    smtp_password: str | None = Field(None, alias='SMTP_PASSWORD')
    smtp_use_tls: bool = Field(False, alias='SMTP_USE_TLS')


settings = Settings()


