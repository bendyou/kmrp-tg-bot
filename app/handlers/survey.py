from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants import BLOCK_ORDER, BLOCK_NAMES
from app.fsm.survey import SurveyStates, BLOCK_STATE_MAP
from app.keyboards.answer_keyboard import choice_keyboard, speech_keyboard, next_block_keyboard
from app.services.question_service import question_service
from app.db.models import Question

router = Router()


async def show_current_question(message: Message, state: FSMContext, session: AsyncSession):
    data = await state.get_data()
    age_code = data["age_code"]
    block_idx = data["current_block_index"]
    q_idx = data["current_question_index"]

    if block_idx >= len(BLOCK_ORDER):
        await state.clear()
        await message.answer("Диагностика уже завершена. Отправьте /start чтобы начать заново.")
        return

    block_code = BLOCK_ORDER[block_idx]

    questions = await question_service.get_questions(session, age_code, block_code)
    if not questions:
        return

    question: Question = questions[q_idx]
    block_num = block_idx + 1
    block_name = BLOCK_NAMES[block_code]

    text = f"<b>Блок {block_num} из {len(BLOCK_ORDER)}. {block_name}</b>\n\n{question.text}"

    if block_code == "speech":
        kb = speech_keyboard(question.options)
    else:
        kb = choice_keyboard(block_code, question.order_num, question.options)

    await message.answer(text, reply_markup=kb, parse_mode="HTML")


@router.callback_query(F.data == "start_blocks")
async def cb_start_blocks(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    data = await state.get_data()
    block_code = BLOCK_ORDER[data["current_block_index"]]
    await state.set_state(BLOCK_STATE_MAP[block_code])
    await callback.message.edit_reply_markup(reply_markup=None)
    await show_current_question(callback.message, state, session)
    await callback.answer()


@router.callback_query(F.data == "next_block")
async def cb_next_block(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    data = await state.get_data()
    block_code = BLOCK_ORDER[data["current_block_index"]]
    await state.set_state(BLOCK_STATE_MAP[block_code])
    await callback.message.edit_reply_markup(reply_markup=None)
    await show_current_question(callback.message, state, session)
    await callback.answer()


@router.callback_query(F.data.startswith("answer:"))
async def cb_answer(callback: CallbackQuery, state: FSMContext, session: AsyncSession, bot: Bot):
    _, block_code, q_num_str, score_str = callback.data.split(":")
    score = int(score_str)

    data = await state.get_data()
    scores = data["scores"]
    scores[block_code] = scores.get(block_code, 0) + score

    await _advance(callback, state, session, bot, scores, data)


@router.callback_query(F.data.startswith("speech:"))
async def cb_speech(callback: CallbackQuery, state: FSMContext, session: AsyncSession, bot: Bot):
    speech_level = int(callback.data.split(":")[1])
    data = await state.get_data()
    scores = data["scores"]
    await state.update_data(speech_level=speech_level)

    await _advance(callback, state, session, bot, scores, data)


async def _advance(
    callback: CallbackQuery,
    state: FSMContext,
    session: AsyncSession,
    bot: Bot,
    scores: dict,
    data: dict,
):
    age_code = data["age_code"]
    block_idx = data["current_block_index"]
    q_idx = data["current_question_index"]
    block_code = BLOCK_ORDER[block_idx]

    questions = await question_service.get_questions(session, age_code, block_code)
    next_q_idx = q_idx + 1

    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.answer()

    if next_q_idx < len(questions):
        await state.update_data(scores=scores, current_question_index=next_q_idx)
        await show_current_question(callback.message, state, session)
        return

    next_block_idx = block_idx + 1
    await state.update_data(scores=scores, current_block_index=next_block_idx, current_question_index=0)

    if next_block_idx >= len(BLOCK_ORDER):
        from app.handlers.result import process_and_send_result
        await process_and_send_result(callback.message, state, session, bot, user=callback.from_user)
        return

    await state.set_state(BLOCK_STATE_MAP[BLOCK_ORDER[next_block_idx]])
    await callback.message.answer(
        "Спасибо ❤️\nПереходим к следующему блоку.",
        reply_markup=next_block_keyboard(),
    )
