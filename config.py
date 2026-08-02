"""Конфигурация бота AnonimDefense."""

import os

from dotenv import load_dotenv

load_dotenv()


def _bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on", "да"}


# Токен от @BotFather
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "8116305681:AAHGY2fsRKtVv6M12FUtqO74TUqWYhJ4-FE").strip()

# Ссылка на тех. поддержку (юзернейм, чат или ссылка на пост)
SUPPORT_URL: str = os.getenv("SUPPORT_URL", "https://t.me/AnonimDefenseSupport").strip()

# Текст кнопки поддержки. В кнопках Telegram НЕ поддерживает премиум-эмодзи,
# поэтому здесь обычный эмодзи (см. README).
SUPPORT_BUTTON_TEXT: str = os.getenv("SUPPORT_BUTTON_TEXT", "🛠 Тех. Поддержка")

# Файл, где хранится список чатов с включённой защитой
DB_PATH: str = os.getenv("DB_PATH", "data/chats.json")

# Не удалять автопересылки постов из привязанного канала в чат обсуждений.
# True — комментарии под постами продолжают работать (рекомендуется).
KEEP_LINKED_CHANNEL_POSTS: bool = _bool("KEEP_LINKED_CHANNEL_POSTS", True)

# Включать ли защиту сразу при добавлении бота в чат (если прав хватает)
AUTO_ENABLE_ON_JOIN: bool = _bool("AUTO_ENABLE_ON_JOIN", False)

# Отвечать ли не-админам на попытку использовать команды
REPLY_TO_NON_ADMINS: bool = _bool("REPLY_TO_NON_ADMINS", False)
