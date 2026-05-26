from typing import Callable, Any
from datetime import datetime, timedelta
from collections import defaultdict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from app.config import settings


class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self):
        self._last_request: dict[int, datetime] = defaultdict(lambda: datetime.min)

    async def __call__(self, handler: Callable, event: TelegramObject, data: dict) -> Any:
        user = getattr(event, "from_user", None)
        if user:
            now = datetime.now()
            if now - self._last_request[user.id] < timedelta(seconds=settings.RATE_LIMIT_SECONDS):
                return
            self._last_request[user.id] = now
        return await handler(event, data)
