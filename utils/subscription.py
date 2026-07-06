from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramAPIError
import logging

from database.db import db

logger = logging.getLogger(__name__)


async def check_subscription(bot: Bot, user_id: int) -> bool:
    """Foydalanuvchi barcha homiy kanallarga a'zo yoki a'zo emasligini tekshiradi."""
    channels = await db.get_all_channels()
    if not channels:
        return True  # Kanallar yo'q bo'lsa — o'tkazib yuboramiz

    for ch in channels:
        try:
            member = await bot.get_chat_member(chat_id=ch["channel_id"], user_id=user_id)
            # Agar a'zo, admin yoki egasi bo'lsa — OK
            if member.status in ["member", "administrator", "creator"]:
                continue
            else:
                return False
        except TelegramAPIError as e:
            logger.warning("Kanal tekshiruvida xatolik: %s — %s", ch["channel_id"], e)
            return False

    return True
