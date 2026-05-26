from typing import Callable, Any
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from aiogram.filters import Filter
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.db.repository import AdminRepository


class RoleMiddleware(BaseMiddleware):
    async def __call__(self, handler: Callable, event: TelegramObject, data: dict) -> Any:
        user = data.get("event_from_user")
        if user:
            if user.id in settings.ADMIN_IDS:
                data["is_admin"] = True
            else:
                session: AsyncSession = data.get("session")
                if session:
                    admin = await AdminRepository(session).get(user.id)
                    data["is_admin"] = admin is not None and admin.is_active
                else:
                    data["is_admin"] = False
        else:
            data["is_admin"] = False
        return await handler(event, data)


class RequireAdmin(Filter):
    async def __call__(self, event: Message | CallbackQuery, is_admin: bool = False) -> bool:
        return is_admin
