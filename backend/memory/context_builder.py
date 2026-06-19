"""
Context Builder - Build LLM context from memory.
"""
import logging
from typing import List, Dict, Tuple

logger = logging.getLogger(__name__)


class ContextBuilder:
    def __init__(self, max_context_messages: int = 10):
        self.max_context_messages = max_context_messages

    def build_context(
        self,
        user_message: str,
        recent_history: List[Dict[str, str]],
        summaries: List[str],
        language: str = "fr"
    ) -> Tuple[str, str]:
        """Build summary_context and recent_history strings."""
        if summaries:
            summary_context = "Resumes des sessions precedentes:\n"
            for i, summary in enumerate(summaries[-5:], 1):
                summary_context += f"Session {i}: {summary}\n"
        else:
            summary_context = "Aucun historique de sessions precedentes."

        if recent_history:
            recent = recent_history[-self.max_context_messages:]
            parts = []
            for msg in recent:
                parts.append(msg["role"] + ": " + msg["content"])
            recent_history_str = "\n".join(parts)
        else:
            recent_history_str = "Debut de la conversation."

        return summary_context, recent_history_str

    def format_messages_for_llm(
        self,
        system_prompt: str,
        user_message: str,
        history: List[Dict[str, str]]
    ) -> List[Dict[str, str]]:
        messages = [{"role": "system", "content": system_prompt}]
        for msg in history[-self.max_context_messages:]:
            if msg["role"] != "system":
                messages.append(msg)
        messages.append({
            "role": "user",
            "content": [{"type": "text", "text": user_message}]
        })
        return messages
