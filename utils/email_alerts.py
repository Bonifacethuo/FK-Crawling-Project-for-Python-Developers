from aiosmtplib import SMTP
from email.message import EmailMessage
from .config import settings
from .logger import get_logger


logger = get_logger(__name__)


async def send_email(subject: str, body: str) -> None:
    if not settings.email_enabled:
        logger.info('Email disabled; skipping send: %s', subject)
        return

    msg = EmailMessage()
    msg['From'] = settings.email_from
    msg['To'] = settings.email_to
    msg['Subject'] = subject
    msg.set_content(body)

    use_tls = settings.smtp_use_tls
    smtp = SMTP(hostname=settings.smtp_host, port=settings.smtp_port, use_tls=use_tls)
    try:
        await smtp.connect()
        if settings.smtp_username and settings.smtp_password:
            await smtp.login(settings.smtp_username, settings.smtp_password)
        await smtp.send_message(msg)
        await smtp.quit()
        logger.info('Email sent: %s', subject)
    except Exception as exc:
        logger.exception('Failed to send email: %s', exc)


