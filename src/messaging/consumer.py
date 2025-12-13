from __future__ import annotations

import json
import logging
import aio_pika

from src.email.schemas import EmailMessagePayload
from src.email.templates import EmailTemplateRenderer
from src.email.client import EmailClient

logger = logging.getLogger("worker.consumer")


async def start_consumer(
    *,
    connection: aio_pika.RobustConnection,
    queue_name: str,
    email_client: EmailClient,
) -> None:
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=10)

    queue = await channel.declare_queue(queue_name, durable=True)
    
    print("✅ Email worker is running and listening to queue ...")

    renderer = EmailTemplateRenderer()

    async with queue.iterator() as q:
        async for message in q:
            async with message.process(requeue=True):
                payload_raw = json.loads(message.body.decode("utf-8"))
                payload = EmailMessagePayload.model_validate(payload_raw)

                # Template + Context
                if payload.type == "welcome":
                    rendered = renderer.render("welcome", {"name": payload.name})
                else:  # otp
                    rendered = renderer.render("otp", {
                        "name": payload.name,
                        "code": payload.code,
                        "expires_minutes": payload.expires_minutes,
                    })

                await email_client.send(
                    to=str(payload.to),
                    subject=rendered.subject,
                    text=rendered.text,
                    html=rendered.html,
                )

                logger.info("Processed message", extra={"type": payload.type, "to": str(payload.to)})
