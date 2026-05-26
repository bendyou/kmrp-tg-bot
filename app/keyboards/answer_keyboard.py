from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from app.db.models import Question


def choice_keyboard(block_code: str, question_order: int, options: list) -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(
            text=opt.text,
            callback_data=f"answer:{block_code}:{question_order}:{int(opt.score)}",
        )
        for opt in sorted(options, key=lambda o: -o.score)
    ]
    return InlineKeyboardMarkup(inline_keyboard=[buttons])


def speech_keyboard(options: list) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(
            text=opt.text,
            callback_data=f"speech:{int(opt.score)}",
        )]
        for opt in sorted(options, key=lambda o: o.score)
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def next_block_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Дальше", callback_data="next_block"),
    ]])


def continue_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="▶ Продолжить", callback_data="start_blocks"),
    ]])


def resume_or_reset_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="▶ Продолжить", callback_data="continue_survey"),
        InlineKeyboardButton(text="🔄 Начать заново", callback_data="reset_survey"),
    ]])
