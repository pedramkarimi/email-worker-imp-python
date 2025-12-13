from __future__ import annotations

import aio_pika


async def create_connection(rabbitmq_url: str) -> aio_pika.RobustConnection:
    return await aio_pika.connect_robust(rabbitmq_url)
