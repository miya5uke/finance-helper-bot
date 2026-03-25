import sqlite3
from datetime import datetime

def init_db():
    with sqlite3.connect("finance.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                registered_at TEXT
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                type TEXT CHECK(type IN ('income', 'expense')),
                amount REAL,
                category TEXT,
                description TEXT,
                date TEXT,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        """)
        conn.commit()

def add_user(user_id, username):
    with sqlite3.connect("finance.db") as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO users VALUES (?, ?, ?)",
                       (user_id, username, datetime.now().isoformat()))
        conn.commit()

def add_transaction(user_id, trans_type, amount, category, description=""):
    with sqlite3.connect("finance.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO transactions (user_id, type, amount, category, description, date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, trans_type, amount, category, description, datetime.now().isoformat()))
        conn.commit()
        return cursor.lastrowid

def get_transactions(user_id, period_days=30):
    with sqlite3.connect("finance.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT type, amount, category, description, date
            FROM transactions
            WHERE user_id = ? AND date >= datetime('now', ?)
            ORDER BY date DESC
        """, (user_id, f'-{period_days} days'))
        return cursor.fetchall()
def get_all_transactions(user_id):
    """Возвращает все транзакции пользователя (для экспорта)."""
    with sqlite3.connect("finance.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT type, amount, category, description, date
            FROM transactions
            WHERE user_id = ?
            ORDER BY date DESC
        """, (user_id,))
        return cursor.fetchall()
