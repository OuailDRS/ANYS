from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class User(BaseModel):
    id: str
    name: Optional[str] = None
    preferred_language: str = "fr"
    created_at: Optional[str] = None
    last_active_at: Optional[str] = None

class Message(BaseModel):
    id: str
    session_id: str
    role: str  # 'patient', 'assistant', 'system'
    content: str
    audio_path: Optional[str] = None
    emotion_detected: Optional[str] = None
    created_at: Optional[str] = None

class Session(BaseModel):
    id: str
    user_id: str
    started_at: Optional[str] = None
    ended_at: Optional[str] = None
    summary: Optional[str] = None
    summary_model: Optional[str] = None
    message_count: int = 0
    is_active: bool = True
    messages: List[Message] = []

class HistoryResponse(BaseModel):
    user_id: str
    sessions: List[Session]
