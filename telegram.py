# -*- coding: utf-8 -*-
import httpx
from ..config import TG_BOT_TOKEN, TG_CHAT_ID

async def notify(text: str) -> None:
    if not TG_BOT_TOKEN or not TG_CHAT_ID:
        return
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            await client.post(
                f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendMessage",
                json={"chat_id": TG_CHAT_ID, "text": text, "parse_mode": "HTML"},
            )
    except Exception:
        # тихо игнорируем, чтобы уведомления не ломали API
        pass
