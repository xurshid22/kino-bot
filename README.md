# Kino Bot 🎬

Professional Telegram Kino Bot — aiogram v3 yordamida yaratilgan.

## ✨ Imkoniyatlar

### Foydalanuvchi (User)
- `/start` — Ro'yxatdan o'tish va salomlashish
- Kino kodini yuborib kinoni topish (masalan: `105`)
- Majburiy homiy kanal a'zoligi (subscribe to unlock)
- Kino yuborilganda share tugmasi
- Ko'rishlar soni avtomatik hisoblanadi

### Admin Panel
- `/admin` — Admin panelni ochish
- 📊 Statistika (jami userlar, bugungi, jami kinolar)
- 🎬 Kino qo'shish (FSM: kod → nom → video/havola)
- 🗑 Kino o'chirish (kod bo'yicha)
- 📋 Kino ro'yxati
- 📢 Reklama tarqatish (matn, rasm, video — barcha userlarga)
- 🔗 Homiy kanallar boshqaruvi (qo'shish, o'chirish, ro'yxat)

## 📁 Loyiha tuzilishi

```
kino-bot/
├── main.py              # Bot ishga tushirish
├── config.py            # Konfiguratsiya (.env)
├── requirements.txt     # Python kutubxonalari
├── .env.example         # Muhit o'zgaruvchilari namunasi
├── database/
│   ├── __init__.py
│   └── db.py            # Asinxron DB (aiosqlite)
├── handlers/
│   ├── __init__.py
│   ├── user.py          # User router (start, kino qidirish, sub check)
│   └── admin.py         # Admin router (panel, kino, reklama, kanal)
├── keyboards/
│   ├── __init__.py
│   └── keyboards.py     # Inline va Reply tugmalar
├── states/
│   ├── __init__.py
│   └── states.py        # FSM holatlari
└── utils/
    ├── __init__.py
    └── subscription.py  # A'zolik tekshiruvi
```

## 🚀 O'rnatish

```bash
cd kino-bot
pip install -r requirements.txt
cp .env.example .env
# .env faylini to'ldiring: BOT_TOKEN, ADMIN_IDS
python main.py
```

## ⚙️ .env konfiguratsiyasi

```env
BOT_TOKEN=your_bot_token
ADMIN_IDS=123456789,987654321
DB_TYPE=sqlite
DB_PATH=kino_bot.db
```

## 🛠 Texnologiyalar

- **Python 3.11+**
- **aiogram v3** — Telegram bot framework
- **aiosqlite** — Asinxron SQLite
- **pydantic-settings** — Konfiguratsiya boshqaruvi
- **FSM** — Holat mashinasi (kino qo'shish, reklama)
- **Routerlar** — Modul handler tizimi

## 🚀 Render deploy

Bu loyiha Render.com ga oddiygina deploy qilinishi mumkin. Render uchun qo'shimcha fayl `render.yaml` va `Procfile` mavjud.

1. GitHub repozitoriyani Render boshqaruv paneliga ulang.
2. `main.py` avtomatik ravishda `PORT` muhit o'zgaruvchisidan foydalanadi.
3. Render servisida quyidagicha sozlang:
   - **Build Command:** `pip install --upgrade pip && pip install -r requirements.txt`
   - **Start Command:** `python main.py`
   - **Environment Variables:** `BOT_TOKEN`, `ADMIN_IDS`, `DB_PATH=kino_bot.db`

Agar Blueprint tanlanayotgan bo'lsa, `render.yaml` fayli yordamida servis sozlamasi avtomatik aniqlanadi.
