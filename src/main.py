from __future__ import annotations
import asyncio
import logging
from src.core.config import settings
from src.messaging.connection import create_connection
from src.messaging.consumer import start_consumer
from src.email.client import EmailClient

logging.basicConfig(level=logging.INFO)

async def _run() -> None:
    conn = await create_connection(settings.RABBITMQ_URL)
    email_client = EmailClient(settings)

    await start_consumer(
        connection=conn,
        queue_name=settings.WELCOME_EMAIL_QUEUE,
        email_client=email_client,
    )


def main() -> None:
    try:
        print("✅ Starting email worker...")
        asyncio.run(_run())
    except KeyboardInterrupt:
        print("✅ Email worker stopped by user")
        pass


if __name__ == "__main__":
    main()
