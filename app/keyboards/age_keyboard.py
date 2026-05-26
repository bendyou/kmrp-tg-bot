from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from app.constants import AGE_MAP


def age_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(
            text=f"{v['emoji']} {v['name']}",
            callback_data=f"age_select:{code}",
        )
        for code, v in AGE_MAP.items()
    ]
    rows = [buttons[i:i+2] for i in range(0, len(buttons), 2)]
    return InlineKeyboardMarkup(inline_keyboard=rows)
