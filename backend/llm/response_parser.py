"""
Response parser for LLM output.
"""
import re
from typing import Dict, Optional

def parse_response(response_text: str) -> Dict[str, str]:
    """
    Parse and clean the LLM response.
    Returns dict with 'text' and optional 'emotion'.
    """
    text = response_text.strip()
    # Remove any markdown code blocks if present
    text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)
    # Remove excessive whitespace
    text = re.sub(r'\n{3,}', '\n\n', text)
    return {"text": text}

def detect_urgency(text: str) -> bool:
    """Detect if the patient message contains urgent content."""
    urgent_patterns = [
        r'suicid', r'mourir', r'mort', r'en finir', r'plus rien',
        r'suicide', r'kill myself', r'end my life', r'want to die',
        r'self.?harm', r'automutilation', r'cutting',
        r'violence', r'abuse', r'urgence',
    ]
    text_lower = text.lower()
    for pattern in urgent_patterns:
        if re.search(pattern, text_lower):
            return True
    return False

def extract_emotion(text: str) -> str:
    """Extract dominant emotion from text (simple keyword-based)."""
    text_lower = text.lower()
    emotions = {
        "anxiety": ["stress", "anxieux", "anxiété", "inquiet", "peur", "panique", "worried", "anxious", "scared", "nervous"],
        "sadness": ["triste", "tristesse", "déprimé", "morose", "solitude", "seul", "sad", "depressed", "lonely", "unhappy"],
        "anger": ["fâché", "colère", "énervé", "frustré", "irrité", "angry", "mad", "frustrated", "irritated"],
        "joy": ["content", "heureux", "joie", "bien", "merveilleux", "happy", "joy", "wonderful", "great"],
        "neutral": []
    }
    scores = {}
    for emotion, keywords in emotions.items():
        if not keywords:
            continue
        scores[emotion] = sum(1 for kw in keywords if kw in text_lower)
    if not scores or all(v == 0 for v in scores.values()):
        return "neutral"
    return max(scores, key=scores.get)
