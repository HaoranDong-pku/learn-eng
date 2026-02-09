import sqlite3
from config import DB_PATH


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS practice_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material_id TEXT NOT NULL,
            sentence_index INTEGER NOT NULL,
            original_text TEXT NOT NULL,
            transcribed_text TEXT,
            accuracy REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_sessions_material
            ON practice_sessions(material_id);

        CREATE INDEX IF NOT EXISTS idx_sessions_created
            ON practice_sessions(created_at);

        CREATE TABLE IF NOT EXISTS custom_materials (
            id TEXT PRIMARY KEY,
            youtube_id TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            speaker TEXT NOT NULL,
            difficulty TEXT NOT NULL CHECK(difficulty IN ('beginner','intermediate','upper')),
            wpm INTEGER NOT NULL,
            description_zh TEXT DEFAULT '用户添加的自定义材料',
            segment_start REAL DEFAULT 0,
            segment_end REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    conn.close()
