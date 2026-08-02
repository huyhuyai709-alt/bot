"""Клавиатуры бота."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import SUPPORT_BUTTON_TEXT, SUPPORT_URL


def support_kb() -> InlineKeyboardMarkup:
    """Инлайн-кнопка тех. поддержки.

    ВАЖНО: Telegram не рендерит премиум-эмодзи в тексте кнопок (там нет
    entities), поэтому используется обычный эмодзи из SUPPORT_BUTTON_TEXT.
    """
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=SUPPORT_BUTTON_TEXT, url=SUPPORT_URL)]
        ]
    )
