"""AnonimDefense — бот, удаляющий сообщения, отправленные от лица канала.

Запуск:  python bot.py
"""

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, BotCommandScopeAllChatAdministrators

from config import BOT_TOKEN, DB_PATH
from handlers import chat_events, commands, protection
from storage import Storage

logger = logging.getLogger("anonimdefense")


async def set_commands(bot: Bot) -> None:
    await bot.set_my_commands(
        [
            BotCommand(command="anondefon", description="Включить защиту"),
            BotCommand(command="anondefoff", description="Выключить защиту"),
        ],
        scope=BotCommandScopeAllChatAdministrators(),
    )


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )

    if not BOT_TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN — заполните .env")

    db = Storage(DB_PATH)
    await db.init()

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(db=db)

    # Порядок важен: сначала команды, потом удаление сообщений
    dp.include_router(commands.router)
    dp.include_router(chat_events.router)
    dp.include_router(protection.router)

    await set_commands(bot)
    me = await bot.get_me()
    logger.info("Запущен @%s", me.username)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
