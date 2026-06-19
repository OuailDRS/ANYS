"""
Memory Store - SQLite CRUD for sessions and messages.
"""
import os
import uuid
import logging
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

from database.connection import get_connection, init_db


class MemoryStore:
    """SQLite-based memory store for conversations."""

    def __init__(self, db_path: Optional[str] = None):
        if db_path:
            os.environ["MEMORY_DB_PATH"] = db_path
        self._ensure_db()

    def _ensure_db(self):
        try:
            init_db()
            logger.info("Memory database initialized.")
        except Exception as e:
            logger.warning(f"Database init: {e}")

    def get_or_create_user(self, user_id: str, language: str = "fr") -> Dict[str, Any]:
        conn = get_connection()
        try:
            cursor = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            user = cursor.fetchone()
            if user:
                conn.execute("UPDATE users SET last_active_at = ? WHERE id = ?",
                    (datetime.now(timezone.utc).isoformat(), user_id))
                conn.commit()
                return dict(user)
            conn.execute("INSERT INTO users (id, preferred_language, last_active_at) VALUES (?, ?, ?)",
                (user_id, language, datetime.now(timezone.utc).isoformat()))
            conn.commit()
            return {"id": user_id, "preferred_language": language}
        finally:
            conn.close()

    def create_session(self, user_id: str) -> str:
        session_id = str(uuid.uuid4())
        conn = get_connection()
        try:
            conn.execute("INSERT INTO sessions (id, user_id) VALUES (?, ?)", (session_id, user_id))
            conn.commit()
            return session_id
        finally:
            conn.close()

    def get_active_session(self, user_id: str) -> Optional[Dict[str, Any]]:
        conn = get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM sessions WHERE user_id = ? AND is_active = 1 ORDER BY started_at DESC LIMIT 1",
                (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def end_session(self, session_id: str):
        conn = get_connection()
        try:
            conn.execute("UPDATE sessions SET is_active = 0, ended_at = ? WHERE id = ?",
                (datetime.now(timezone.utc).isoformat(), session_id))
            conn.commit()
        finally:
            conn.close()

    def update_session_summary(self, session_id: str, summary: str, model: str = "bart-large-cnn"):
        conn = get_connection()
        try:
            conn.execute("UPDATE sessions SET summary = ?, summary_model = ? WHERE id = ?",
                (summary, model, session_id))
            conn.commit()
        finally:
            conn.close()

    def increment_message_count(self, session_id: str):
        conn = get_connection()
        try:
            conn.execute("UPDATE sessions SET message_count = message_count + 1 WHERE id = ?",
                (session_id,))
            conn.commit()
        finally:
            conn.close()

    def add_message(self, session_id: str, role: str, content: str,
                    audio_path: Optional[str] = None,
                    emotion_detected: Optional[str] = None) -> str:
        message_id = str(uuid.uuid4())
        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO messages (id, session_id, role, content, audio_path, emotion_detected) VALUES (?, ?, ?, ?, ?, ?)",
                (message_id, session_id, role, content, audio_path, emotion_detected))
            conn.commit()
            self.increment_message_count(session_id)
            return message_id
        finally:
            conn.close()

    def get_session_messages(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        conn = get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM messages WHERE session_id = ? ORDER BY created_at DESC LIMIT ?",
                (session_id, limit))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def get_recent_context(self, session_id: str, count: int = 10) -> List[Dict[str, str]]:
        messages = self.get_session_messages(session_id, limit=count)
        messages.reverse()
        context = []
        for msg in messages:
            role = "user" if msg["role"] == "patient" else "assistant"
            context.append({"role": role, "content": msg["content"]})
        return context

    def get_user_sessions(self, user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        conn = get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM sessions WHERE user_id = ? ORDER BY started_at DESC LIMIT ?",
                (user_id, limit))
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def get_session_summary(self, session_id: str) -> Optional[str]:
        conn = get_connection()
        try:
            cursor = conn.execute("SELECT summary FROM sessions WHERE id = ?", (session_id,))
            row = cursor.fetchone()
            return row["summary"] if row and row["summary"] else None
        finally:
            conn.close()

    def get_all_summaries(self, user_id: str, limit: int = 10) -> List[str]:
        conn = get_connection()
        try:
            cursor = conn.execute(
                "SELECT summary FROM sessions WHERE user_id = ? AND summary IS NOT NULL ORDER BY started_at DESC LIMIT ?",
                (user_id, limit))
            return [row["summary"] for row in cursor.fetchall()]
        finally:
            conn.close()

    def delete_session(self, session_id: str):
        conn = get_connection()
        try:
            conn.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
            conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
            conn.commit()
        finally:
            conn.close()
