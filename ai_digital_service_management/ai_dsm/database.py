import sqlite3, os
DB_PATH = os.path.join(os.path.dirname(__file__), "dsm.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, email TEXT, title TEXT, description TEXT,
            category TEXT, priority TEXT, sentiment TEXT, confidence REAL,
            team TEXT, suggestion TEXT,
            status TEXT DEFAULT 'Open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
