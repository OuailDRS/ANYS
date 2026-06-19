from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# ─── Chat Models ───

class VoiceChatRequest(BaseModel):
    user_id: str = Field(default="default_user", description="Patient identifier")

class TextChatRequest(BaseModel):
    user_id: str = Field(default="default_user", description="Patient identifier")
    text: str = Field(..., min_length=1, description="Message text")
    session_id: Optional[str] = Field(None, description="Existing session ID")
    language: Optional[str] = Field(None, description="fr or en")

class ChatResponse(BaseModel):
    session_id: str
    user_id: str
    patient_text: str
    assistant_text: str
    audio_base64: Optional[str] = None
    emotion_detected: Optional[str] = None

class TranscribeResponse(BaseModel):
    text: str
    language: str
    confidence: float

class SynthesizeRequest(BaseModel):
    text: str = Field(..., min_length=1)
    language: str = Field(default="fr", pattern="^(fr|en)$")

class SynthesizeResponse(BaseModel):
    audio_base64: str
    sample_rate: int
