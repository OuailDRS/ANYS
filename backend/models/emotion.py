from pydantic import BaseModel, Field
from typing import Optional

class EmotionAnalysis(BaseModel):
    text: str
    sentiment: str  # positive, negative, neutral
    sentiment_score: float  # 0.0 to 1.0
    urgency: bool = False
    detected_language: str
