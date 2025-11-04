import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from utils.config import settings
from utils.logger import get_logger
from .change_detector import run_change_detection
from .reporter import generate_daily_report
from utils.email_alerts import send_email


logger = get_logger(__name__)


async def daily_job():
    logger.info('Daily scheduler job started')
    result = await run_change_detection()
    logger.info('Change detection result: %s', result)
    report_path = await generate_daily_report('json')
    logger.info('Daily report generated: %s', report_path)
    if (result.get('created', 0) + result.get('updated', 0)) > 0:
        await send_email('Books changes detected', f'Result: {result}\nReport: {report_path}')


def main():
    scheduler = AsyncIOScheduler()
    scheduler.add_job(daily_job, CronTrigger.from_crontab(settings.schedule_cron))
    scheduler.start()
    logger.info('Scheduler started with cron: %s', settings.schedule_cron)
    try:
        asyncio.get_event_loop().run_forever()
    except (KeyboardInterrupt, SystemExit):
        logger.info('Scheduler stopped')


if __name__ == '__main__':
    main()


