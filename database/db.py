import aiosqlite
import logging
from typing import Optional, List, Any

from config import settings

logger = logging.getLogger(__name__)

# ─── JADVAL YARATISH ───────────────────────────────────────────
INIT_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id INTEGER UNIQUE NOT NULL,
    username TEXT,
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'active'
);

CREATE TABLE IF NOT EXISTS movies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    file_id TEXT,
    link TEXT,
    views_count INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS channels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_id TEXT UNIQUE NOT NULL,
    title TEXT,
    invite_link TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id INTEGER UNIQUE NOT NULL,
    username TEXT,
    added_by INTEGER,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


class Database:
    """Asinxron ma'lumotlar bazasi bilan ishlash (aiosqlite)."""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._conn: Optional[aiosqlite.Connection] = None

    async def connect(self):
        """Bazaga ulanish va jadvallarni yaratish."""
        self._conn = await aiosqlite.connect(self.db_path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.executescript(INIT_SQL)
        await self._conn.commit()
        logger.info("✅ Ma'lumotlar bazasi ulandi: %s", self.db_path)

    async def close(self):
        if self._conn:
            await self._conn.close()
            logger.info("🔴 Ma'lumotlar bazasi yopildi.")

    # ─── USERS ────────────────────────────────────────────────

    async def add_user(self, telegram_id: int, username: str | None):
        """Yangi foydalanuvchini qo'shadi (agar mavjud bo'lmasa)."""
        await self._conn.execute(
            "INSERT OR IGNORE INTO users (telegram_id, username) VALUES (?, ?)",
            (telegram_id, username),
        )
        await self._conn.commit()

    async def get_user(self, telegram_id: int) -> Optional[aiosqlite.Row]:
        async with self._conn.execute(
            "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
        ) as cur:
            return await cur.fetchone()

    async def count_users(self) -> int:
        async with self._conn.execute("SELECT COUNT(*) FROM users") as cur:
            row = await cur.fetchone()
            return row[0]

    async def count_today_users(self) -> int:
        async with self._conn.execute(
            "SELECT COUNT(*) FROM users WHERE DATE(joined_at) = DATE('now')"
        ) as cur:
            row = await cur.fetchone()
            return row[0]

    async def get_all_active_users(self) -> List[aiosqlite.Row]:
        async with self._conn.execute(
            "SELECT telegram_id FROM users WHERE status = 'active'"
        ) as cur:
            return await cur.fetchall()

    async def ban_user(self, telegram_id: int):
        await self._conn.execute(
            "UPDATE users SET status = 'banned' WHERE telegram_id = ?", (telegram_id,)
        )
        await self._conn.commit()

    # ─── MOVIES ───────────────────────────────────────────────

    async def add_movie(self, code: str, title: str, file_id: str = None, link: str = None):
        await self._conn.execute(
            "INSERT OR REPLACE INTO movies (code, title, file_id, link) VALUES (?, ?, ?, ?)",
            (code, title, file_id, link),
        )
        await self._conn.commit()

    async def get_movie_by_code(self, code: str) -> Optional[aiosqlite.Row]:
        async with self._conn.execute(
            "SELECT * FROM movies WHERE code = ?", (code,)
        ) as cur:
            return await cur.fetchone()

    async def count_movies(self) -> int:
        async with self._conn.execute("SELECT COUNT(*) FROM movies") as cur:
            row = await cur.fetchone()
            return row[0]

    async def increment_views(self, code: str):
        await self._conn.execute(
            "UPDATE movies SET views_count = views_count + 1 WHERE code = ?", (code,)
        )
        await self._conn.commit()

    async def delete_movie(self, code: str) -> bool:
        cur = await self._conn.execute("DELETE FROM movies WHERE code = ?", (code,))
        await self._conn.commit()
        return cur.rowcount > 0

    async def get_all_movies(self) -> List[aiosqlite.Row]:
        async with self._conn.execute("SELECT * FROM movies ORDER BY id DESC") as cur:
            return await cur.fetchall()

    # ─── CHANNELS ─────────────────────────────────────────────

    async def add_channel(self, channel_id: str, title: str, invite_link: str):
        await self._conn.execute(
            "INSERT OR REPLACE INTO channels (channel_id, title, invite_link) VALUES (?, ?, ?)",
            (channel_id, title, invite_link),
        )
        await self._conn.commit()

    async def get_all_channels(self) -> List[aiosqlite.Row]:
        async with self._conn.execute("SELECT * FROM channels") as cur:
            return await cur.fetchall()

    async def delete_channel(self, channel_id: str) -> bool:
        cur = await self._conn.execute(
            "DELETE FROM channels WHERE channel_id = ?", (channel_id,)
        )
        await self._conn.commit()
        return cur.rowcount > 0

    # ─── ADMINS ───────────────────────────────────────────────

    async def add_admin(self, telegram_id: int, username: str = None, added_by: int = None):
        """Yangi admin qo'shadi (agar mavjud bo'lmasa)."""
        await self._conn.execute(
            "INSERT OR IGNORE INTO admins (telegram_id, username, added_by) VALUES (?, ?, ?)",
            (telegram_id, username, added_by),
        )
        await self._conn.commit()

    async def remove_admin(self, telegram_id: int) -> bool:
        """Adminni o'chiradi."""
        cur = await self._conn.execute(
            "DELETE FROM admins WHERE telegram_id = ?", (telegram_id,)
        )
        await self._conn.commit()
        return cur.rowcount > 0

    async def get_all_admins(self) -> List[aiosqlite.Row]:
        async with self._conn.execute("SELECT * FROM admins ORDER BY added_at DESC") as cur:
            return await cur.fetchall()

    async def is_db_admin(self, telegram_id: int) -> bool:
        """DB'da admin mavjudligini tekshiradi."""
        async with self._conn.execute(
            "SELECT 1 FROM admins WHERE telegram_id = ?", (telegram_id,)
        ) as cur:
            return await cur.fetchone() is not None

    async def count_admins(self) -> int:
        async with self._conn.execute("SELECT COUNT(*) FROM admins") as cur:
            row = await cur.fetchone()
            return row[0]


# Global DB instance
db = Database(settings.DB_PATH)
