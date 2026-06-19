"""
Voice utilities for TTS post-processing.
"""
import re

def normalize_text(text: str, language: str = "fr") -> str:
    text = re.sub(r"[*_~#]", "", text)
    text = re.sub(r"[\s]+", " ", text).strip()
    text = re.sub(r"[\(\)]", "", text)
    return text

def split_into_sentences(text: str) -> list:
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return [s.strip() for s in sentences if s.strip()]

def estimate_duration(text: str, words_per_minute: int = 150) -> float:
    word_count = len(text.split())
    return (word_count / words_per_minute) * 60
