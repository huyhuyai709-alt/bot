"""Основная логика: удаление сообщений, отправленных от лица канала."""

import logging

from aiogram import Bot, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import Message

import texts
from config import KEEP_LINKED_CHANNEL_POSTS
from storage import Storage

logger = logging.getLogger(__name__)

router = Router(name="protection")


def _is_channel_message(message: Message) -> bool:
    """Сообщение отправлено от имени постороннего канала?

    sender_chat есть у:
      * сообщений от канала            -> sender_chat.id != chat.id  (удаляем)
      * анонимных админов группы       -> sender_chat.id == chat.id  (не трогаем)
      * автопересылок из привязанного канала -> is_automatic_forward
    """
    sender_chat = message.sender_chat
    if sender_chat is None:
        return False
    if sender_chat.id == message.chat.id:
        return False
    if KEEP_LINKED_CHANNEL_POSTS and message.is_automatic_forward:
        return False
    return True


async def _handle(message: Message, bot: Bot, db: Storage) -> None:
    if not db.is_enabled(message.chat.id):
        return
    if not _is_channel_message(message):
        return

    try:
        await bot.delete_message(message.chat.id, message.message_id)
        logger.info(
            "Deleted message %s from channel %s in chat %s",
            message.message_id,
            message.sender_chat.id,
            message.chat.id,
        )
    except TelegramAPIError as e:
        logger.warning("Delete failed in %s: %s", message.chat.id, e)
        # Скорее всего сняли права — предупреждаем и выключаем защиту
        await db.disable(message.chat.id)
        try:
            await bot.send_message(message.chat.id, texts.NO_RIGHTS)
        except TelegramAPIError:
            pass


@router.message()
async def on_message(message: Message, bot: Bot, db: Storage) -> None:
    await _handle(message, bot, db)


@router.edited_message()
async def on_edited_message(message: Message, bot: Bot, db: Storage) -> None:
    await _handle(message, bot, db)


@router.channel_post()
async def on_channel_post(message: Message, bot: Bot, db: Storage) -> None:
    await _handle(message, bot, db)
