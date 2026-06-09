import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_FILE = DATA_DIR / "chat.db"


class Database:
    def __init__(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def _get_connection(self):
        return sqlite3.connect(DB_FILE)

    def _initialize_database(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    peer_node_id TEXT NOT NULL,
                    sender_name TEXT NOT NULL,
                    message_text TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def insert_chat_message(self, peer_node_id, sender_name, message_text):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO chat_messages (peer_node_id, sender_name, message_text)
                VALUES (?, ?, ?)
            """, (peer_node_id, sender_name, message_text))
            conn.commit()

    def get_chat_messages(self, peer_node_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT sender_name, message_text, created_at
                FROM chat_messages
                WHERE peer_node_id = ?
                ORDER BY id ASC
            """, (peer_node_id,))
            rows = cursor.fetchall()

        return [
            {
                "sender_name": row[0],
                "message_text": row[1],
                "created_at": row[2],
            }
            for row in rows
        ]