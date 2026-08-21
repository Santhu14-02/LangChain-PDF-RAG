import sqlite3
import os
from datetime import datetime


# ============================================================
# DATABASE LOCATION
# ============================================================

DB_DIR = "data"
DB_PATH = os.path.join(DB_DIR, "chats.db")


# ============================================================
# INITIALIZE DATABASE
# ============================================================

def init_db():
    """Create database and tables if they don't exist."""

    os.makedirs(DB_DIR, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    # --------------------------------------------------------
    # CHATS TABLE
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            chat_id TEXT PRIMARY KEY,
            pdf_name TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    # --------------------------------------------------------
    # MESSAGES TABLE
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            message_id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            chunks TEXT,
            created_at TEXT NOT NULL,

            FOREIGN KEY (chat_id)
            REFERENCES chats(chat_id)
            ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()


# ============================================================
# CREATE CHAT
# ============================================================

def create_chat(chat_id, pdf_name):
    """Create a new chat."""

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    now = datetime.now().isoformat()

    cursor.execute(
        """
        INSERT INTO chats (
            chat_id,
            pdf_name,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            chat_id,
            pdf_name,
            now,
            now,
        ),
    )

    connection.commit()
    connection.close()


# ============================================================
# SAVE MESSAGE
# ============================================================

def save_message(
    chat_id,
    role,
    content,
    chunks=None,
):
    """Save a chat message."""

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    now = datetime.now().isoformat()

    chunks_text = None

    if chunks:
        chunks_text = "\n\n---CHUNK---\n\n".join(
            chunks
        )

    cursor.execute(
        """
        INSERT INTO messages (
            chat_id,
            role,
            content,
            chunks,
            created_at
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            chat_id,
            role,
            content,
            chunks_text,
            now,
        ),
    )

    # Update chat timestamp
    cursor.execute(
        """
        UPDATE chats
        SET updated_at = ?
        WHERE chat_id = ?
        """,
        (
            now,
            chat_id,
        ),
    )

    connection.commit()
    connection.close()


# ============================================================
# GET ALL CHATS
# ============================================================

def get_all_chats():
    """Return all chats, newest first."""

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            chat_id,
            pdf_name,
            created_at,
            updated_at
        FROM chats
        ORDER BY updated_at DESC
        """
    )

    rows = cursor.fetchall()

    connection.close()

    chats = []

    for row in rows:

        chats.append(
            {
                "chat_id": row[0],
                "pdf_name": row[1],
                "created_at": row[2],
                "updated_at": row[3],
            }
        )

    return chats


# ============================================================
# GET CHAT MESSAGES
# ============================================================

def get_messages(chat_id):
    """Return all messages belonging to a chat."""

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            role,
            content,
            chunks
        FROM messages
        WHERE chat_id = ?
        ORDER BY message_id ASC
        """,
        (chat_id,),
    )

    rows = cursor.fetchall()

    connection.close()

    messages = []

    for role, content, chunks_text in rows:

        chunks = []

        if chunks_text:

            chunks = chunks_text.split(
                "\n\n---CHUNK---\n\n"
            )

        message = {
            "role": role,
            "content": content,
        }

        if chunks:
            message["chunks"] = chunks

        messages.append(message)

    return messages


# ============================================================
# GET CHAT
# ============================================================

def get_chat(chat_id):
    """Return one complete chat."""

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            chat_id,
            pdf_name,
            created_at,
            updated_at
        FROM chats
        WHERE chat_id = ?
        """,
        (chat_id,),
    )

    row = cursor.fetchone()

    connection.close()

    if row is None:
        return None

    return {
        "chat_id": row[0],
        "pdf_name": row[1],
        "created_at": row[2],
        "updated_at": row[3],
        "messages": get_messages(chat_id),
    }


# ============================================================
# DELETE CHAT
# ============================================================

def delete_chat(chat_id):
    """Delete a chat and its messages."""

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM messages WHERE chat_id = ?",
        (chat_id,),
    )

    cursor.execute(
        "DELETE FROM chats WHERE chat_id = ?",
        (chat_id,),
    )

    connection.commit()
    connection.close()