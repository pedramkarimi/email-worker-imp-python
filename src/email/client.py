from __future__ import annotations

import logging
from email.message import EmailMessage
from typing import Sequence

import aiosmtplib
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger("worker.email")


class EmailSendError(Exception):
    pass


class EmailClient:
    def __init__(self, settings) -> None:
        self.s = settings

    def _msg(self, *, to: str | Sequence[str], subject: str, text: str | None, html: str | None) -> EmailMessage:
        if not text and not html:
            raise ValueError("text or html is required")

        msg = EmailMessage()
        msg["From"] = f"{self.s.EMAIL_FROM_NAME} <{self.s.EMAIL_FROM}>" if self.s.EMAIL_FROM_NAME else self.s.EMAIL_FROM
        msg["To"] = to if isinstance(to, str) else ", ".join(to)
        msg["Subject"] = subject

        if text and html:
            msg.set_content(text)
            msg.add_alternative(html, subtype="html")
        elif html:
            msg.add_alternative(html, subtype="html")
        else:
            msg.set_content(text)

        return msg

    @retry(
        reraise=True,
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=1, min=1, max=6),
        retry=retry_if_exception_type((aiosmtplib.errors.SMTPException, OSError, TimeoutError)),
    )
    async def send(self, *, to: str | Sequence[str], subject: str, text: str | None, html: str | None) -> None:
        msg = self._msg(to=to, subject=subject, text=text, html=html)

        recipients: list[str] = [to] if isinstance(to, str) else list(to)

        try:
            await aiosmtplib.send(
                msg,
                hostname=self.s.SMTP_HOST,
                port=self.s.SMTP_PORT,
                username=self.s.SMTP_USERNAME,
                password=self.s.SMTP_PASSWORD,
                timeout=self.s.SMTP_TIMEOUT,
                use_tls=self.s.SMTP_USE_TLS,
                start_tls=self.s.SMTP_STARTTLS,
                recipients=recipients,
            )
            logger.info("Email sent", extra={"to": recipients, "subject": subject})
        except Exception as e:
            logger.exception("Email send failed", extra={"to": recipients, "subject": subject})
            raise EmailSendError(str(e)) from e
