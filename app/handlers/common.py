from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from app.constants import WELCOME_TEXT, AGE_MAP, AGE_INTROS, BLOCK_ORDER, SCORE_BLOCKS
from app.fsm.survey import SurveyStates, BLOCK_STATE_MAP
from app.keyboards.age_keyboard import age_keyboard
from app.keyboards.answer_keyboard import continue_keyboard, resume_or_reset_keyboard

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    current_state = await state.get_state()
    active_survey_states = [s.state for s in [
        SurveyStates.intro_shown,
        SurveyStates.block_communication, SurveyStates.block_speech,
        SurveyStates.block_behavior, SurveyStates.block_emotions,
        SurveyStates.block_selfcare, SurveyStates.block_sensory,
        SurveyStates.block_medical, SurveyStates.block_parent,
    ]]

    if current_state in active_survey_states:
        data = await state.get_data()
        age_code = data.get("age_code", "")
        age_name = AGE_MAP.get(age_code, {}).get("name", "")
        await message.answer(
            f"Вы начали диагностику (возраст: {age_name}), но не завершили её.\n"
            "Хотите продолжить с того места, где остановились?",
            reply_markup=resume_or_reset_keyboard(),
        )
        return

    await state.clear()
    await state.set_state(SurveyStates.waiting_for_age)
    await message.answer(WELCOME_TEXT, reply_markup=age_keyboard())


@router.message(Command("reset"))
async def cmd_reset(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Сессия сброшена. Отправьте /start чтобы начать заново.")


@router.callback_query(F.data == "reset_survey")
async def cb_reset_survey(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(SurveyStates.waiting_for_age)
    await callback.message.edit_text(WELCOME_TEXT, reply_markup=age_keyboard())
    await callback.answer()


@router.callback_query(F.data == "continue_survey")
async def cb_continue_survey(callback: CallbackQuery, state: FSMContext, session):
    from app.handlers.survey import show_current_question
    await callback.answer()
    await show_current_question(callback.message, state, session)


@router.callback_query(F.data.startswith("age_select:"))
async def cb_age_select(callback: CallbackQuery, state: FSMContext):
    age_code = callback.data.split(":")[1]
    if age_code not in AGE_MAP:
        await callback.answer("Неизвестный возраст.")
        return

    await state.set_state(SurveyStates.intro_shown)
    await state.update_data(
        age_code=age_code,
        scores={b: 0 for b in SCORE_BLOCKS},
        speech_level=None,
        current_block_index=0,
        current_question_index=0,
    )
    await callback.message.edit_text(
        AGE_INTROS[age_code],
        reply_markup=continue_keyboard(),
        parse_mode="HTML",
    )
    await callback.answer()
