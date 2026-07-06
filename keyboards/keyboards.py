from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from database.db import db


# ─── USER KEYBOARDS ─────────────────────────────────────────────

async def get_subscription_keyboard() -> InlineKeyboardMarkup:
    """Homiy kanallar uchun tugmalar + tekshirish tugmasi."""
    builder = InlineKeyboardBuilder()
    channels = await db.get_all_channels()
    for ch in channels:
        builder.button(text=f"📢 {ch['title']}", url=ch["invite_link"])
    builder.button(text="✅ Tekshirish", callback_data="check_subscription")
    builder.adjust(1)
    return builder.as_markup()


def get_share_keyboard(movie_code: str, movie_title: str) -> InlineKeyboardMarkup:
    """Kino yuborilganda ostiga share tugmasi."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📤 Ulashish",
                    url=f"https://t.me/share/url?url=&text=🎬 {movie_title} — kino kodi: {movie_code}",
                )
            ]
        ]
    )


# ─── ADMIN KEYBOARDS ────────────────────────────────────────────

def get_admin_panel_keyboard() -> ReplyKeyboardMarkup:
    """Admin panel asosiy menyusi."""
    builder = ReplyKeyboardBuilder()
    builder.button(text="📊 Statistika")
    builder.button(text="🎬 Kino Qo'shish")
    builder.button(text="🗑 Kino O'chirish")
    builder.button(text="📢 Reklama Yuborish")
    builder.button(text="🔗 Homiy Kanallar")
    builder.button(text="👤 Adminlar")
    builder.button(text="📋 Kino Ro'yxati")
    builder.button(text="🔒 Panelni Yopish")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


def get_admins_keyboard() -> InlineKeyboardMarkup:
    """Adminlar boshqaruvi menyusi."""
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Admin Qo'shish", callback_data="admin_add_admin")
    builder.button(text="➖ Admin O'chirish", callback_data="admin_del_admin")
    builder.button(text="📋 Adminlar Ro'yxati", callback_data="admin_list_admins")
    builder.button(text="⬅️ Ortga", callback_data="admin_back")
    builder.adjust(1)
    return builder.as_markup()


def get_admin_channels_keyboard() -> InlineKeyboardMarkup:
    """Homiy kanallar boshqaruvi."""
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Kanal Qo'shish", callback_data="admin_add_channel")
    builder.button(text="➖ Kanal O'chirish", callback_data="admin_del_channel")
    builder.button(text="📋 Kanallar Ro'yxati", callback_data="admin_list_channels")
    builder.button(text="⬅️ Ortga", callback_data="admin_back")
    builder.adjust(1)
    return builder.as_markup()


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """FSM holatlarida bekor qilish tugmasi."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Bekor qilish")]],
        resize_keyboard=True,
    )


def get_confirm_keyboard() -> InlineKeyboardMarkup:
    """Reklama tasdiqlash tugmasi."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Tasdiqlash", callback_data="broadcast_confirm"),
                InlineKeyboardButton(text="❌ Bekor qilish", callback_data="broadcast_cancel"),
            ]
        ]
    )


def get_channels_list_keyboard(channels) -> InlineKeyboardMarkup:
    """Kanallarni o'chirish uchun ro'yxat."""
    builder = InlineKeyboardBuilder()
    for ch in channels:
        builder.button(
            text=f"🗑 {ch['title']}",
            callback_data=f"del_channel_{ch['channel_id']}",
        )
    builder.button(text="⬅️ Ortga", callback_data="admin_channels")
    builder.adjust(1)
    return builder.as_markup()


def get_admins_list_keyboard(admins) -> InlineKeyboardMarkup:
    """Adminlarni o'chirish uchun ro'yxat."""
    builder = InlineKeyboardBuilder()
    for admin in admins:
        name = admin["username"] or admin["telegram_id"]
        builder.button(
            text=f"🗑 {name} ({admin['telegram_id']})",
            callback_data=f"del_admin_{admin['telegram_id']}",
        )
    builder.button(text="⬅️ Ortga", callback_data="admin_admins")
    builder.adjust(1)
    return builder.as_markup()
