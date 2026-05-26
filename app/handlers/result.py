from aiogram import Bot
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.fsm.survey import SurveyStates
from app.services.calculator import Calculator
from app.services.result_builder import ResultBuilder
from app.services.notification import NotificationService
from app.db.models import CompletedResult
from app.db.repository import ResultRepository
from app.keyboards.cta_keyboard import cta_keyboard
from app.helpers.telegram_utils import split_long_message


async def process_and_send_result(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    bot: Bot,
    user=None,
):
    data = await state.get_data()
    age_code = data["age_code"]
    scores = data["scores"]
    speech_level = data.get("speech_level")

    calc = Calculator().calculate(scores, speech_level, age_code)
    result_text, cta_buttons = await ResultBuilder(session).build(
        calc, scores, speech_level, age_code
    )

    if user is None:
        user = message.from_user

    db_result = CompletedResult(
        user_id=user.id if user else 0,
        username=user.username if user else None,
        first_name=user.first_name if user else "",
        last_name=user.last_name if user else None,
        age_code=age_code,
        result_level=calc.result_level,
        life_model=calc.life_model,
        average_score=calc.average_score,
        scores=scores,
        speech_level=speech_level,
        weak_blocks=calc.weak_blocks,
        uneven_profile=calc.uneven_profile,
        critical_block_flag=calc.critical_block_flag,
        result_text=result_text,
    )
    await ResultRepository(session).save(db_result)
    await state.set_state(SurveyStates.result_shown)

    parts = split_long_message(result_text)
    for i, part in enumerate(parts):
        kb = cta_keyboard(cta_buttons) if i == len(parts) - 1 else None
        await message.answer(part, reply_markup=kb, parse_mode="HTML")

    await NotificationService(bot, session).notify_new_result(
        user_id=user.id if user else 0,
        username=user.username if user else None,
        first_name=user.first_name if user else "",
        age_code=age_code,
        result_level=calc.result_level,
        life_model=calc.life_model,
        weak_blocks=calc.weak_blocks,
    )
