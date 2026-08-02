"""Вспомогательные функции: проверка админа и прав бота."""

import logging

from aiogram import Bot
from aiogram.enums import ChatMemberStatus, ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.types import Message

logger = logging.getLogger(__name__)

ADMIN_STATUSES = {ChatMemberStatus.CREATOR, ChatMemberStatus.ADMINISTRATOR}


async def is_admin(bot: Bot, message: Message) -> bool:
    """Может ли автор сообщения управлять ботом.

    - В канале писать может только админ -> True.
    - Анонимный админ группы (sender_chat == сам чат) -> True.
    - Сообщение от постороннего канала -> False.
    - Обычный пользователь -> проверяем статус в чате.
    """
    chat = message.chat

    if chat.type == ChatType.CHANNEL:
        return True

    if message.sender_chat is not None:
        return message.sender_chat.id == chat.id

    user = message.from_user
    if user is None:
        return False

    try:
        member = await bot.get_chat_member(chat.id, user.id)
    except TelegramAPIError as e:
        logger.warning("get_chat_member failed in %s: %s", chat.id, e)
        return False

    return member.status in ADMIN_STATUSES


async def bot_can_delete(bot: Bot, chat_id: int) -> bool:
    """Есть ли у бота право удалять сообщения в чате."""
    try:
        me = await bot.get_chat_member(chat_id, bot.id)
    except TelegramAPIError as e:
        logger.warning("get_chat_member(me) failed in %s: %s", chat_id, e)
        return False

    if me.status != ChatMemberStatus.ADMINISTRATOR:
        return False

    return bool(getattr(me, "can_delete_messages", False))
