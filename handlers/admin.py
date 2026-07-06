import asyncio
import logging
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from config import settings
from database.db import db
from states.states import (
    AddMovieStates,
    BroadcastStates,
    AddChannelStates,
    DeleteMovieStates,
    DeleteChannelStates,
    AddAdminStates,
    DeleteAdminStates,
)
from keyboards.keyboards import (
    get_admin_panel_keyboard,
    get_cancel_keyboard,
    get_confirm_keyboard,
    get_admin_channels_keyboard,
    get_channels_list_keyboard,
    get_admins_keyboard,
    get_admins_list_keyboard,
)

logger = logging.getLogger(__name__)

router = Router(name="admin")


# ─── ADMIN FILTER ────────────────────────────────────────────────

async def is_admin(user_id: int) -> bool:
    """Admin ekanligini tekshiradi — .env va DB'dan."""
    # 1. .env'dagi super-adminlar (o'chirilmaydi)
    if user_id in settings.admin_ids:
        return True
    # 2. DB'da qo'shilgan adminlar
    return await db.is_db_admin(user_id)


# ─── /ADMIN ──────────────────────────────────────────────────────

@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    if not await is_admin(message.from_user.id):
        await message.answer("⛔ Sizda admin huquqi yo'q!")
        return

    await state.clear()
    await message.answer(
        "👑 <b>Admin Panel</b>\n\nKerakli bo'limni tanlang:",
        reply_markup=get_admin_panel_keyboard(),
    )


# ─── PANELNI YOPISH ──────────────────────────────────────────────

@router.message(F.text == "🔒 Panelni Yopish")
async def close_admin_panel(message: Message, state: FSMContext):
    if not await is_admin(message.from_user.id):
        return
    await state.clear()
    from aiogram.types import ReplyKeyboardRemove
    await message.answer("✅ Admin panel yopildi.", reply_markup=ReplyKeyboardRemove())


# ─── 📊 STATISTIKA ───────────────────────────────────────────────

@router.message(F.text == "📊 Statistika")
async def admin_statistics(message: Message):
    if not await is_admin(message.from_user.id):
        return

    total_users = await db.count_users()
    today_users = await db.count_today_users()
    total_movies = await db.count_movies()
    total_admins = await db.count_admins()

    text = (
        "📊 <b>Bot Statistikasi</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{total_users}</b>\n"
        f"📅 Bugun qo'shilganlar: <b>{today_users}</b>\n"
        f"🎬 Jami kinolar: <b>{total_movies}</b>\n"
        f"👤 Adminlar: <b>{total_admins + len(settings.admin_ids)}</b>\n"
    )
    await message.answer(text)


# ─── 🎬 KINO QO'SHISH (FSM) ─────────────────────────────────────

@router.message(F.text == "🎬 Kino Qo'shish")
async def admin_add_movie_start(message: Message, state: FSMContext):
    if not await is_admin(message.from_user.id):
        return
    await state.set_state(AddMovieStates.waiting_for_code)
    await message.answer(
        "🎬 <b>Kino qo'shish</b>\n\n1️⃣ Kino kodini kiriting:\n\n<i>Masalan: 105</i>",
        reply_markup=get_cancel_keyboard(),
    )


@router.message(AddMovieStates.waiting_for_code)
async def admin_add_movie_code(message: Message, state: FSMContext):
    code = message.text.strip()
    if not code.isdigit():
        await message.answer("❌ Kod faqat raqamlardan iborat bo'lishi kerak! Qaytadan kiriting:")
        return

    existing = await db.get_movie_by_code(code)
    if existing:
        await message.answer(f"⚠️ <b>{code}</b> kodi allaqachon band! Boshqa kod kiriting:")
        return

    await state.update_data(code=code)
    await state.set_state(AddMovieStates.waiting_for_title)
    await message.answer("2️⃣ Kino nomini kiriting:")


@router.message(AddMovieStates.waiting_for_title)
async def admin_add_movie_title(message: Message, state: FSMContext):
    title = message.text.strip()
    await state.update_data(title=title)
    await state.set_state(AddMovieStates.waiting_for_video)
    await message.answer(
        "3️⃣ Kino videosini yuboring (file_id olish uchun)\n"
        "yoki matn ko'rinishida havolani yuboring:\n\n"
        "<i>Video yuborishni xohlamasangiz 'skip' deb yozing.</i>"
    )


@router.message(AddMovieStates.waiting_for_video, F.video | F.text)
async def admin_add_movie_video(message: Message, state: FSMContext):
    data = await state.get_data()
    code = data["code"]
    title = data["title"]

    file_id = None
    link = None

    if message.video:
        file_id = message.video.file_id
    elif message.text:
        text = message.text.strip()
        if text.lower() == "skip":
            pass
        else:
            link = text

    try:
        await db.add_movie(code=code, title=title, file_id=file_id, link=link)
        await message.answer(
            f"✅ <b>Kino muvaffaqiyatli qo'shildi!</b>\n\n"
            f"🔢 Kod: <code>{code}</code>\n"
            f"🎬 Nomi: {title}\n"
            f"📁 Video: {'✅ Bor' if file_id else '❌ Yoq'}\n"
            f"🔗 Havola: {'✅ Bor' if link else '❌ Yoq'}",
            reply_markup=get_admin_panel_keyboard(),
        )
    except Exception as e:
        logger.error("Kino qo'shishda xatolik: %s", e)
        await message.answer(
            f"❌ Xatolik yuz berdi: {e}",
            reply_markup=get_admin_panel_keyboard(),
        )

    await state.clear()


# ─── 🗑 KINO O'CHIRISH (FSM) ────────────────────────────────────

@router.message(F.text == "🗑 Kino O'chirish")
async def admin_delete_movie_start(message: Message, state: FSMContext):
    if not await is_admin(message.from_user.id):
        return
    await state.set_state(DeleteMovieStates.waiting_for_code)
    await message.answer(
        "🗑 <b>Kino o'chirish</b>\n\nO'chirmoqchi bo'lgan kino kodini kiriting:",
        reply_markup=get_cancel_keyboard(),
    )


@router.message(DeleteMovieStates.waiting_for_code)
async def admin_delete_movie_code(message: Message, state: FSMContext):
    code = message.text.strip()
    if not code.isdigit():
        await message.answer("❌ Kod faqat raqam bo'lishi kerak! Qaytadan:")
        return

    deleted = await db.delete_movie(code)
    if deleted:
        await message.answer(
            f"✅ <b>{code}</b> kodli kino o'chirildi!",
            reply_markup=get_admin_panel_keyboard(),
        )
    else:
        await message.answer(
            f"❌ <b>{code}</b> kodli kino topilmadi!",
            reply_markup=get_admin_panel_keyboard(),
        )
    await state.clear()


# ─── 📋 KINO RO'YXATI ───────────────────────────────────────────

@router.message(F.text == "📋 Kino Ro'yxati")
async def admin_movie_list(message: Message):
    if not await is_admin(message.from_user.id):
        return

    movies = await db.get_all_movies()
    if not movies:
        await message.answer("📭 Bazada kinolar yo'q.")
        return

    text = "📋 <b>Kino Ro'yxati</b>\n\n"
    for m in movies[:50]:
        text += f"🔢 <code>{m['code']}</code> — 🎬 {m['title']} (👁 {m['views_count']})\n"

    if len(movies) > 50:
        text += f"\n... va yana {len(movies) - 50} ta kino."

    await message.answer(text)


# ─── 📢 REKLAMA YUBORISH (FSM) ──────────────────────────────────

@router.message(F.text == "📢 Reklama Yuborish")
async def admin_broadcast_start(message: Message, state: FSMContext):
    if not await is_admin(message.from_user.id):
        return
    await state.set_state(BroadcastStates.waiting_for_content)
    await message.answer(
        "📢 <b>Reklama yuborish</b>\n\n"
        "Tarqatmoqchi bo'lgan xabarni yuboring (matn, rasm, video):\n\n"
        "<i>Xabar tayyor bo'lgach, tasdiqlash so'raladi.</i>",
        reply_markup=get_cancel_keyboard(),
    )


@router.message(BroadcastStates.waiting_for_content)
async def admin_broadcast_content(message: Message, state: FSMContext):
    """Admin xabarini saqlaymiz va tasdiqlash so'raymiz."""
    await state.update_data(
        broadcast_content_type=message.content_type,
        broadcast_text=message.html_text if message.text else None,
        broadcast_caption=message.caption if message.caption else None,
    )

    if message.photo:
        await state.update_data(broadcast_photo_id=message.photo[-1].file_id)
    elif message.video:
        await state.update_data(broadcast_video_id=message.video.file_id)
    elif message.animation:
        await state.update_data(broadcast_animation_id=message.animation.file_id)

    await state.set_state(BroadcastStates.waiting_for_confirm)
    await message.answer(
        "⬆️ Yuqoridagi xabar barcha foydalanuvchilarga yuboriladi.\n\nTasdiqlaysizmi?",
        reply_markup=get_confirm_keyboard(),
    )


@router.callback_query(BroadcastStates.waiting_for_confirm, F.data == "broadcast_confirm")
async def admin_broadcast_confirm(callback: CallbackQuery, state: FSMContext):
    """Reklamani barcha faol foydalanuvchilarga tarqatish."""
    data = await state.get_data()
    await state.clear()

    users = await db.get_all_active_users()
    total = len(users)
    sent = 0
    failed = 0

    await callback.message.edit_text(f"📤 Tarqatish boshlandi... Jami: {total} ta foydalanuvchi.")

    bot = callback.bot
    content_type = data.get("broadcast_content_type")
    text = data.get("broadcast_text")
    caption = data.get("broadcast_caption")
    photo_id = data.get("broadcast_photo_id")
    video_id = data.get("broadcast_video_id")
    animation_id = data.get("broadcast_animation_id")

    for user in users:
        try:
            if content_type == "text" and text:
                await bot.send_message(user["telegram_id"], text)
            elif content_type == "photo" and photo_id:
                await bot.send_photo(user["telegram_id"], photo_id, caption=caption or "")
            elif content_type == "video" and video_id:
                await bot.send_video(user["telegram_id"], video_id, caption=caption or "")
            elif content_type == "animation" and animation_id:
                await bot.send_animation(user["telegram_id"], animation_id, caption=caption or "")
            sent += 1
        except Exception as e:
            logger.warning("Reklama yuborilmadi: %s — %s", user["telegram_id"], e)
            failed += 1
        await asyncio.sleep(0.05)

    await callback.message.answer(
        f"✅ <b>Tarqatish yakunlandi!</b>\n\n"
        f"📤 Yuborildi: <b>{sent}</b>\n"
        f"❌ Muvaffaqiyatsiz: <b>{failed}</b>\n"
        f"👥 Jami: <b>{total}</b>",
        reply_markup=get_admin_panel_keyboard(),
    )
    await callback.answer()


@router.callback_query(BroadcastStates.waiting_for_confirm, F.data == "broadcast_cancel")
async def admin_broadcast_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Reklama bekor qilindi.")
    await callback.message.answer("Admin panel:", reply_markup=get_admin_panel_keyboard())
    await callback.answer()


# ─── 🔗 HOMIY KANALLAR ──────────────────────────────────────────

@router.message(F.text == "🔗 Homiy Kanallar")
async def admin_channels_menu(message: Message):
    if not await is_admin(message.from_user.id):
        return
    await message.answer("🔗 <b>Homiy Kanallar</b>\n\nKerakli amalni tanlang:", reply_markup=get_admin_channels_keyboard())


@router.callback_query(F.data == "admin_channels")
async def cb_admin_channels(callback: CallbackQuery):
    await callback.message.edit_text(
        "🔗 <b>Homiy Kanallar</b>\n\nKerakli amalni tanlang:",
        reply_markup=get_admin_channels_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "admin_back")
async def cb_admin_back(callback: CallbackQuery):
    await callback.message.delete()
    await callback.answer()


# ➕ Kanal Qo'shish
@router.callback_query(F.data == "admin_add_channel")
async def cb_add_channel_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddChannelStates.waiting_for_channel_id)
    await callback.message.edit_text(
        "➕ <b>Kanal qo'shish</b>\n\n1️⃣ Kanal ID sini kiriting:\n\n"
        "<i>Masalan: -1001234567890</i>\n\n"
        "ℹ️ Kanal ID sini olish uchun @userinfobot ga xabar yuboring."
    )
    await callback.answer()


@router.message(AddChannelStates.waiting_for_channel_id)
async def add_channel_id(message: Message, state: FSMContext):
    channel_id = message.text.strip()
    await state.update_data(channel_id=channel_id)
    await state.set_state(AddChannelStates.waiting_for_title)
    await message.answer("2️⃣ Kanal nomini kiriting:")


@router.message(AddChannelStates.waiting_for_title)
async def add_channel_title(message: Message, state: FSMContext):
    title = message.text.strip()
    await state.update_data(title=title)
    await state.set_state(AddChannelStates.waiting_for_invite_link)
    await message.answer("3️⃣ Kanalning taklif havolasini kiriting:\n\n<i>Masalan: https://t.me/kanal_nomi</i>")


@router.message(AddChannelStates.waiting_for_invite_link)
async def add_channel_link(message: Message, state: FSMContext):
    invite_link = message.text.strip()
    data = await state.get_data()

    try:
        await db.add_channel(
            channel_id=data["channel_id"],
            title=data["title"],
            invite_link=invite_link,
        )
        await message.answer(
            f"✅ <b>Kanal qo'shildi!</b>\n\n"
            f"📢 Nomi: {data['title']}\n"
            f"🆔 ID: <code>{data['channel_id']}</code>\n"
            f"🔗 Havola: {invite_link}",
            reply_markup=get_admin_panel_keyboard(),
        )
    except Exception as e:
        logger.error("Kanal qo'shishda xatolik: %s", e)
        await message.answer(f"❌ Xatolik: {e}", reply_markup=get_admin_panel_keyboard())

    await state.clear()


# ➖ Kanal O'chirish
@router.callback_query(F.data == "admin_del_channel")
async def cb_delete_channel_start(callback: CallbackQuery, state: FSMContext):
    channels = await db.get_all_channels()
    if not channels:
        await callback.message.edit_text("📭 Kanallar topilmadi.", reply_markup=get_admin_channels_keyboard())
        await callback.answer()
        return

    await callback.message.edit_text(
        "🗑 O'chirmoqchi bo'lgan kanalni tanlang:",
        reply_markup=get_channels_list_keyboard(channels),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("del_channel_"))
async def cb_delete_channel_confirm(callback: CallbackQuery):
    channel_id = callback.data.replace("del_channel_", "")
    deleted = await db.delete_channel(channel_id)
    if deleted:
        await callback.answer("✅ Kanal o'chirildi!", show_alert=True)
        channels = await db.get_all_channels()
        if channels:
            await callback.message.edit_text(
                "🗑 O'chirmoqchi bo'lgan kanalni tanlang:",
                reply_markup=get_channels_list_keyboard(channels),
            )
        else:
            await callback.message.edit_text(
                "📭 Kanallar yo'q.",
                reply_markup=get_admin_channels_keyboard(),
            )
    else:
        await callback.answer("❌ Kanal topilmadi!", show_alert=True)


# 📋 Kanallar Ro'yxati
@router.callback_query(F.data == "admin_list_channels")
async def cb_list_channels(callback: CallbackQuery):
    channels = await db.get_all_channels()
    if not channels:
        await callback.message.edit_text("📭 Kanallar topilmadi.", reply_markup=get_admin_channels_keyboard())
        await callback.answer()
        return

    text = "📋 <b>Homiy Kanallar Ro'yxati</b>\n\n"
    for ch in channels:
        text += f"📢 {ch['title']} — <code>{ch['channel_id']}</code>\n   🔗 {ch['invite_link']}\n\n"

    await callback.message.edit_text(text, reply_markup=get_admin_channels_keyboard())
    await callback.answer()


# ─── 👤 ADMINLAR BOSHQARUVI ─────────────────────────────────────

@router.message(F.text == "👤 Adminlar")
async def admin_admins_menu(message: Message):
    if not await is_admin(message.from_user.id):
        return
    await message.answer("👤 <b>Adminlar boshqaruvi</b>\n\nKerakli amalni tanlang:", reply_markup=get_admins_keyboard())


@router.callback_query(F.data == "admin_admins")
async def cb_admin_admins(callback: CallbackQuery):
    await callback.message.edit_text(
        "👤 <b>Adminlar boshqaruvi</b>\n\nKerakli amalni tanlong:",
        reply_markup=get_admins_keyboard(),
    )
    await callback.answer()


# ➕ Admin Qo'shish (FSM)
@router.callback_query(F.data == "admin_add_admin")
async def cb_add_admin_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddAdminStates.waiting_for_user_id)
    await callback.message.edit_text(
        "➕ <b>Admin qo'shish</b>\n\n"
        "1️⃣ Yangi adminning Telegram ID sini kiriting:\n\n"
        "<i>Masalan: 8071548274</i>\n\n"
        "ℹ️ ID ni olish uchun @userinfobot ga xabar yuboring."
    )
    await callback.answer()


@router.message(AddAdminStates.waiting_for_user_id)
async def add_admin_user_id(message: Message, state: FSMContext):
    text = message.text.strip()
    if not text.lstrip("-").isdigit():
        await message.answer("❌ ID faqat raqam bo'lishi kerak! Qaytadan kiriting:")
        return

    user_id = int(text)

    # O'zini o'zi qo'shishni oldini olish
    if user_id == message.from_user.id:
        await message.answer("⚠️ O'zingizni qo'sha olmaysiz — siz allaqachon adminsiz!")
        return

    # Super-admin (.env) ga qo'shishni oldini olish
    if user_id in settings.admin_ids:
        await message.answer("⚠️ Bu foydalanuvchi allaqachon super-admin (.env)!")
        return

    # DB'da borligini tekshirish
    if await db.is_db_admin(user_id):
        await message.answer("⚠️ Bu foydalanuvchi allaqachon admin!")
        return

    await state.update_data(new_admin_id=user_id)
    await state.set_state(AddAdminStates.waiting_for_username)
    await message.answer(
        "2️⃣ Admin username sini kiriting (ixtiyoriy):\n\n"
        "<i>Agar username bo'lmasa, 'skip' deb yozing.</i>"
    )


@router.message(AddAdminStates.waiting_for_username)
async def add_admin_username(message: Message, state: FSMContext):
    text = message.text.strip()
    username = None if text.lower() == "skip" else text

    data = await state.get_data()
    new_admin_id = data["new_admin_id"]
    added_by = message.from_user.id

    try:
        await db.add_admin(telegram_id=new_admin_id, username=username, added_by=added_by)
        await message.answer(
            f"✅ <b>Yangi admin qo'shildi!</b>\n\n"
            f"🆔 ID: <code>{new_admin_id}</code>\n"
            f"👤 Username: {username or '—'}\n\n"
            f"Endi bu foydalanuvchi <code>/admin</code> buyrug'i orqali admin panelga kira oladi.",
            reply_markup=get_admin_panel_keyboard(),
        )
        logger.info("Yangi admin qo'shildi: %s (qo'shgan: %s)", new_admin_id, added_by)
    except Exception as e:
        logger.error("Admin qo'shishda xatolik: %s", e)
        await message.answer(f"❌ Xatolik: {e}", reply_markup=get_admin_panel_keyboard())

    await state.clear()


# ➖ Admin O'chirish
@router.callback_query(F.data == "admin_del_admin")
async def cb_delete_admin_start(callback: CallbackQuery, state: FSMContext):
    admins = await db.get_all_admins()
    if not admins:
        await callback.message.edit_text("📭 DB'da qo'shilgan adminlar yo'q.\n\n<i>Super-adminlar (.env) o'chirilmaydi.</i>", reply_markup=get_admins_keyboard())
        await callback.answer()
        return

    await callback.message.edit_text(
        "🗑 O'chirmoqchi bo'lgan adminni tanlang:\n\n<i>Super-adminlar (.env) bu yerda ko'rinmaydi.</i>",
        reply_markup=get_admins_list_keyboard(admins),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("del_admin_"))
async def cb_delete_admin_confirm(callback: CallbackQuery):
    admin_id = int(callback.data.replace("del_admin_", ""))

    # Super-adminni o'chirishni oldini olish
    if admin_id in settings.admin_ids:
        await callback.answer("⛔ Super-adminni o'chirib bo'lmaydi!", show_alert=True)
        return

    deleted = await db.remove_admin(admin_id)
    if deleted:
        await callback.answer("✅ Admin o'chirildi!", show_alert=True)
        admins = await db.get_all_admins()
        if admins:
            await callback.message.edit_text(
                "🗑 O'chirmoqchi bo'lgan adminni tanlang:",
                reply_markup=get_admins_list_keyboard(admins),
            )
        else:
            await callback.message.edit_text(
                "📭 Adminlar yo'q.",
                reply_markup=get_admins_keyboard(),
            )
    else:
        await callback.answer("❌ Admin topilmadi!", show_alert=True)


# 📋 Adminlar Ro'yxati
@router.callback_query(F.data == "admin_list_admins")
async def cb_list_admins(callback: CallbackQuery):
    text = "📋 <b>Adminlar Ro'yxati</b>\n\n"

    # Super-adminlar (.env)
    text += "👑 <b>Super-adminlar (.env):</b>\n"
    for sid in settings.admin_ids:
        text += f"   • <code>{sid}</code> — o'chirilmaydi\n"

    # DB adminlari
    admins = await db.get_all_admins()
    if admins:
        text += f"\n👤 <b>Qo'shilgan adminlar:</b>\n"
        for admin in admins:
            name = admin["username"] or "—"
            text += f"   • <code>{admin['telegram_id']}</code> — {name}\n"
    else:
        text += "\n👤 <b>Qo'shilgan adminlar:</b> yo'q\n"

    text += f"\n📊 Jami: <b>{len(settings.admin_ids) + len(admins)}</b> ta admin"

    await callback.message.edit_text(text, reply_markup=get_admins_keyboard())
    await callback.answer()


# ─── ❌ BEKOR QILISH ─────────────────────────────────────────────

@router.message(F.text == "❌ Bekor qilish")
async def cancel_action(message: Message, state: FSMContext):
    if not await is_admin(message.from_user.id):
        return
    await state.clear()
    await message.answer("❌ Amal bekor qilindi.", reply_markup=get_admin_panel_keyboard())
