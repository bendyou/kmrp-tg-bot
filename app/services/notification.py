import logging
from typing import Optional
from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings

logger = logging.getLogger(__name__)

AGE_NAMES = {
    "2_4": "2-4 года", "4_7": "4-7 лет",
    "7_12": "7-12 лет", "12_18": "12-18 лет", "18_25": "18-25 лет",
}


class NotificationService:
    def __init__(self, bot: Bot, session: AsyncSession):
        self.bot = bot

    async def notify_new_result(
        self,
        user_id: int,
        username: Optional[str],
        first_name: str,
        age_code: str,
        result_level: Optional[str],
        life_model: Optional[str],
        weak_blocks: list[str],
    ) -> None:
        level = result_level or life_model
        contact = f"@{username}" if username else f'<a href="tg://user?id={user_id}">{first_name}</a>'

        text = (
            f"🔔 <b>Завершён новый опрос</b>\n\n"
            f"👤 Пользователь: {contact}\n"
            f"🆔 ID: <code>{user_id}</code>\n"
            f"🗓 Возрастная группа: {AGE_NAMES.get(age_code, age_code)}\n"
            f"📊 Результат: <b>{level.upper() if level else '—'}</b>\n"
        )
        if weak_blocks:
            text += f"⚠ Ключевые зоны: {', '.join(weak_blocks)}\n"
        text += f"\n📩 Связаться: {contact}"

        for admin_id in settings.ADMIN_IDS:
            try:
                await self.bot.send_message(admin_id, text, parse_mode="HTML")
            except Exception as e:
                logger.warning(f"Failed to notify admin {admin_id}: {e}")

    async def notify_error(self, error_message: str) -> None:
        text = f"⚠ <b>Ошибка в боте</b>\n\n<pre>{error_message}</pre>"
        for admin_id in settings.ADMIN_IDS:
            try:
                await self.bot.send_message(admin_id, text, parse_mode="HTML")
            except Exception:
                pass
