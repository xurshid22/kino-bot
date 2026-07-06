import logging
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery

from database.db import db
from keyboards.keyboards import get_subscription_keyboard, get_share_keyboard
from utils.subscription import check_subscription

logger = logging.getLogger(__name__)

router = Router(name="user")


# ─── /START ──────────────────────────────────────────────────────

@router.message(CommandStart())
async def cmd_start(message: Message):
    """Foydalanuvchini bazaga qo'shadi va salomlashadi."""
    user = message.from_user
    await db.add_user(telegram_id=user.id, username=user.username)

    welcome_text = (
        f"👋 Assalomu alaykum, <b>{user.first_name}</b>!\n\n"
        f"🎬 <b>Kino Bot</b>ga xush kelibsiz!\n\n"
        f"📥 Kino kodini yuboring va kinoni tomosha qiling.\n"
        f"ℹ️ Misol uchun: <code>105</code>\n\n"
        f"📌 Eslatma: Botdan to'liq foydalanish uchun homiy kanallarga a'zo bo'ling."
    )
    await message.answer(welcome_text)


# ─── KINO QIDIRISH ───────────────────────────────────────────────

@router.message(F.text.regexp(r'^\d+$'))
async def search_movie(message: Message):
    """Faqat raqam yuborilganda kino qidiradi."""
    user_id = message.from_user.id
    code = message.text.strip()

    # 1️⃣ Avval a'zolikni tekshiramiz
    is_subscribed = await check_subscription(message.bot, user_id)
    if not is_subscribed:
        channels = await db.get_all_channels()
        if channels:
            text = (
                "🔒 <b>Iltimos, avval quyidagi kanallarga a'zo bo'ling!</b>\n\n"
                "Kanallarga a'zo bo'lgach, pastdagi <b>✅ Tekshirish</b> tugmasini bosing."
            )
            await message.answer(text, reply_markup=await get_subscription_keyboard())
            return

    # 2️⃣ Kino qidirish
    movie = await db.get_movie_by_code(code)
    if not movie:
        await message.answer(
            "😔 <b>Afsuski, ushbu kod ostida kino topilmadi.</b>\n\n"
            "Kodni to'g'ri kiritganingizni qayta tekshiring."
        )
        return

    # 3️⃣ Kino topildi — yuboramiz
    await db.increment_views(code)
    views = movie["views_count"] + 1

    movie_text = (
        f"🎬 <b>{movie['title']}</b>\n\n"
        f"🔢 Kod: <code>{movie['code']}</code>\n"
        f"👁 Ko'rishlar: {views}\n"
    )
    if movie["link"]:
        movie_text += f"🔗 Havola: {movie['link']}\n"

    share_kb = get_share_keyboard(movie["code"], movie["title"])

    # Video yoki matn yuborish
    if movie["file_id"]:
        await message.answer_video(
            video=movie["file_id"],
            caption=movie_text,
            reply_markup=share_kb,
        )
    else:
        await message.answer(movie_text, reply_markup=share_kb)


# ─── SUBSCRIPTION CHECK CALLBACK ─────────────────────────────────

@router.callback_query(F.data == "check_subscription")
async def cb_check_subscription(callback: CallbackQuery):
    """✅ Tekshirish tugmasi bosilganda qayta tekshiradi."""
    user_id = callback.from_user.id
    is_subscribed = await check_subscription(callback.bot, user_id)

    if is_subscribed:
        await callback.answer("✅ Tasdiqlandi! Endi kino kodini yuboring.", show_alert=True)
        await callback.message.delete()
    else:
        await callback.answer("❌ Siz hali barcha kanallarga a'zo bo'lmagansiz!", show_alert=True)
