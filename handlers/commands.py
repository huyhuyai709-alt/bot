"""Команды: /start, /anondefon, /anondefoff."""

import logging

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

import texts
from config import REPLY_TO_NON_ADMINS
from keyboards import support_kb
from storage import Storage
from utils import bot_can_delete, is_admin

logger = logging.getLogger(__name__)

router = Router(name="commands")

GROUP_TYPES = {ChatType.GROUP, ChatType.SUPERGROUP, ChatType.CHANNEL}


def not_foreign_channel(message: Message) -> bool:
    """Команда пришла НЕ от постороннего канала.

    Нужно, чтобы `/anondefon`, отправленный от лица чужого канала, не
    «съедался» этим роутером, а дошёл до роутера удаления и был удалён.
    """
    return message.sender_chat is None or message.sender_chat.id == message.chat.id


@router.message(CommandStart(), F.chat.type == ChatType.PRIVATE)
async def cmd_start(message: Message) -> None:
    await message.answer(texts.START, reply_markup=support_kb())


@router.message(Command("anondefon", "anondefoff"), F.chat.type == ChatType.PRIVATE)
async def cmd_in_private(message: Message) -> None:
    await message.answer(texts.ONLY_IN_CHATS, reply_markup=support_kb())


async def _enable(message: Message, bot: Bot, db: Storage) -> None:
    if message.chat.type not in GROUP_TYPES:
        return

    if not await is_admin(bot, message):
        if REPLY_TO_NON_ADMINS:
            await _safe_answer(message, texts.ONLY_ADMINS)
        return

    if not await bot_can_delete(bot, message.chat.id):
        await _safe_answer(message, texts.NO_RIGHTS)
        return

    if db.is_enabled(message.chat.id):
        await _safe_answer(message, texts.ALREADY_ENABLED)
        return

    await db.enable(message.chat.id)
    logger.info("Protection enabled in %s", message.chat.id)
    await _safe_answer(message, texts.ENABLED)


async def _disable(message: Message, bot: Bot, db: Storage) -> None:
    if message.chat.type not in GROUP_TYPES:
        return

    if not await is_admin(bot, message):
        if REPLY_TO_NON_ADMINS:
            await _safe_answer(message, texts.ONLY_ADMINS)
        return

    if not db.is_enabled(message.chat.id):
        await _safe_answer(message, texts.ALREADY_DISABLED)
        return

    await db.disable(message.chat.id)
    logger.info("Protection disabled in %s", message.chat.id)
    await _safe_answer(message, texts.DISABLED)


async def _safe_answer(message: Message, text: str) -> None:
    """Ответ, который не роняет бота, если писать нельзя."""
    try:
        await message.answer(text)
    except TelegramAPIError as e:
        logger.warning("Cannot answer in %s: %s", message.chat.id, e)


# --- группы и супергруппы ---
@router.message(Command("anondefon"), not_foreign_channel)
async def cmd_on(message: Message, bot: Bot, db: Storage) -> None:
    await _enable(message, bot, db)


@router.message(Command("anondefoff"), not_foreign_channel)
async def cmd_off(message: Message, bot: Bot, db: Storage) -> None:
    await _disable(message, bot, db)


# --- каналы (там команды приходят как channel_post) ---
@router.channel_post(Command("anondefon"))
async def cmd_on_channel(message: Message, bot: Bot, db: Storage) -> None:
    await _enable(message, bot, db)


@router.channel_post(Command("anondefoff"))
async def cmd_off_channel(message: Message, bot: Bot, db: Storage) -> None:
    await _disable(message, bot, db)
