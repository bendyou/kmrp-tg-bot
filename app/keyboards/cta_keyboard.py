from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def cta_keyboard(buttons: list[dict]) -> InlineKeyboardMarkup | None:
    if not buttons:
        return None
    rows = []
    for btn in buttons:
        if btn.get("url"):
            rows.append([InlineKeyboardButton(text=btn["label"], url=btn["url"])])
        elif btn.get("callback_data"):
            rows.append([InlineKeyboardButton(text=btn["label"], callback_data=btn["callback_data"])])
    return InlineKeyboardMarkup(inline_keyboard=rows) if rows else None
