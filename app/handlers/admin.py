from aiogram import Router, Bot
from aiogram.types import Message
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession

from app.middlewares.role import RequireAdmin
from app.db.repository import ResultRepository
from app.helpers.telegram_utils import split_long_message

router = Router()
router.message.filter(RequireAdmin())


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    await message.answer(
        "✅ Вы в режиме администратора.\n"
        "Вам приходят уведомления о завершённых опросах.\n\n"
        "<b>Команды:</b>\n"
        "/results — последние 10 опросов\n"
        "/result &lt;user_id&gt; — полный результат пользователя\n"
        "/stats — статистика",
        parse_mode="HTML",
    )


@router.message(Command("results"))
async def cmd_results(message: Message, session: AsyncSession):
    results = await ResultRepository(session).get_last(limit=10)
    if not results:
        await message.answer("Нет завершённых опросов.")
        return

    lines = ["📋 <b>Последние 10 опросов:</b>\n"]
    for r in results:
        contact = f"@{r.username}" if r.username else f"ID:{r.user_id}"
        level = r.result_level or r.life_model or "—"
        lines.append(
            f"• {contact} | {r.age_code} | <b>{level}</b> | "
            f"{r.created_at.strftime('%d.%m.%Y %H:%M')}"
        )
    await message.answer("\n".join(lines), parse_mode="HTML")


@router.message(Command("result"))
async def cmd_result(message: Message, session: AsyncSession):
    args = message.text.split()
    if len(args) < 2:
        await message.answer("Использование: /result &lt;user_id&gt;", parse_mode="HTML")
        return

    try:
        user_id = int(args[1])
    except ValueError:
        await message.answer("user_id должен быть числом.")
        return

    result = await ResultRepository(session).get_latest_by_user(user_id)
    if not result:
        await message.answer("Результаты для этого пользователя не найдены.")
        return

    for part in split_long_message(result.result_text or "Нет текста результата."):
        await message.answer(part, parse_mode="HTML")


@router.message(Command("stats"))
async def cmd_stats(message: Message, session: AsyncSession):
    stats = await ResultRepository(session).get_stats()
    text = "📊 <b>Статистика опросов</b>\n\n"
    text += f"Всего опросов: <b>{stats.get('total', 0)}</b>\n\n"

    text += "По возрастным группам:\n"
    for age, count in stats.get("by_age", {}).items():
        text += f"• {age}: {count}\n"

    text += "\nПо уровням:\n"
    for level, count in stats.get("by_level", {}).items():
        text += f"• {level}: {count}\n"

    await message.answer(text, parse_mode="HTML")
