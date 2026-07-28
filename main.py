import asyncio
import logging
import os
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import settings
from database.db import db
from handlers.user import router as user_router
from handlers.admin import router as admin_router

# ─── LOGGING ─────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler("kino_bot.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


async def create_health_server():
    port = int(os.environ.get("PORT", "8080"))

    async def handle(reader, writer):
        await reader.read(1024)
        response = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/plain\r\n"
            "Content-Length: 2\r\n"
            "Connection: close\r\n"
            "\r\n"
            "OK"
        )
        writer.write(response.encode())
        await writer.drain()
        writer.close()

    server = await asyncio.start_server(handle, "0.0.0.0", port)
    logger.info("🌐 Health server listening on port %s", port)
    return server


async def main():
    """Botni ishga tushirish."""
    if not settings.BOT_TOKEN:
        logger.error("❌ BOT_TOKEN .env faylida berilmagan!")
        sys.exit(1)

    # Bot va Dispatcher
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Router'larni ulash (admin birinchi — admin filter'lari ustuvor)
    dp.include_router(admin_router)
    dp.include_router(user_router)

    # Bazaga ulanish
    await db.connect()
    health_server = await create_health_server()

    logger.info("🚀 Kino Bot ishga tushmoqda...")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        health_server.close()
        await health_server.wait_closed()
        await db.close()
        logger.info("🔴 Bot to'xtatildi.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot to'xtatildi.")
