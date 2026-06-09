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
                CREATE TABLE IF NOT EXISTS contacts (
                    node_id TEXT PRIMARY KEY,
                    username TEXT NOT NULL,
                    ip TEXT,
                    tcp_port INTEGER,
                    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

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

    def upsert_contact(self, node_id, username, ip, tcp_port):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO contacts (node_id, username, ip, tcp_port, last_seen)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(node_id) DO UPDATE SET
                    username = excluded.username,
                    ip = excluded.ip,
                    tcp_port = excluded.tcp_port,
                    last_seen = CURRENT_TIMESTAMP
            """, (node_id, username, ip, tcp_port))
            conn.commit()

    def get_all_contacts(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT node_id, username, ip, tcp_port, last_seen
                FROM contacts
                ORDER BY username ASC
            """)
            rows = cursor.fetchall()

        return [
            {
                "node_id": row[0],
                "username": row[1],
                "ip": row[2],
                "tcp_port": row[3],
                "last_seen": row[4],
            }
            for row in rows
        ]

    def get_contact_by_node_id(self, node_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT node_id, username, ip, tcp_port, last_seen
                FROM contacts
                WHERE node_id = ?
            """, (node_id,))
            row = cursor.fetchone()

        if not row:
            return None

        return {
            "node_id": row[0],
            "username": row[1],
            "ip": row[2],
            "tcp_port": row[3],
            "last_seen": row[4],
        }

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