"""Реакция на добавление бота в чат / изменение его прав."""

import logging

from aiogram import Bot, Router
from aiogram.enums import ChatMemberStatus, ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.types import ChatMemberUpdated

import texts
from config import AUTO_ENABLE_ON_JOIN
from storage import Storage
from utils import bot_can_delete

logger = logging.getLogger(__name__)

router = Router(name="chat_events")

LEFT = {ChatMemberStatus.LEFT, ChatMemberStatus.KICKED}
INSIDE = {
    ChatMemberStatus.MEMBER,
    ChatMemberStatus.ADMINISTRATOR,
    ChatMemberStatus.RESTRICTED,
}
CHATS = {ChatType.GROUP, ChatType.SUPERGROUP, ChatType.CHANNEL}


@router.my_chat_member()
async def on_my_status_changed(
    event: ChatMemberUpdated, bot: Bot, db: Storage
) -> None:
    chat = event.chat
    if chat.type not in CHATS:
        return

    old = event.old_chat_member.status
    new = event.new_chat_member.status

    # Бота выгнали
    if new in LEFT:
        await db.disable(chat.id)
        logger.info("Removed from %s, protection disabled", chat.id)
        return

    # Бота добавили
    if old in LEFT and new in INSIDE:
        logger.info("Added to %s (%s)", chat.id, chat.type)
        try:
            await bot.send_message(chat.id, texts.JOINED)
        except TelegramAPIError as e:
            logger.warning("Cannot greet in %s: %s", chat.id, e)

        if AUTO_ENABLE_ON_JOIN and await bot_can_delete(bot, chat.id):
            await db.enable(chat.id)
            try:
                await bot.send_message(chat.id, texts.ENABLED)
            except TelegramAPIError:
                pass
        return

    # Права изменились: сняли право на удаление — защита больше не работает
    if db.is_enabled(chat.id) and not await bot_can_delete(bot, chat.id):
        await db.disable(chat.id)
        logger.info("Lost delete rights in %s, protection disabled", chat.id)
        try:
            await bot.send_message(chat.id, texts.NO_RIGHTS)
        except TelegramAPIError:
            pass
