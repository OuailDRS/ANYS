"""
Nebius LLM Client - OpenAI-compatible client for Nebius API.
"""
import os
import logging
import json
from typing import Optional, List, Dict, Any
from openai import OpenAI

logger = logging.getLogger(__name__)

class NebiusLLMClient:
    """Client for Nebius API using OpenAI-compatible interface."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "nvidia/Nemotron-3-Nano-Omni",
        base_url: str = "https://api.tokenfactory.nebius.com/v1/"
    ):
        self.api_key = api_key or os.environ.get("NEBIUS_API_KEY")
        if not self.api_key:
            raise ValueError(
                "NEBIUS_API_KEY is required. Set it in .env or environment variables."
            )
        self.model = model
        self.client = OpenAI(base_url=base_url, api_key=self.api_key)
        self._last_usage = None
        logger.info(f"Nebius LLM client initialized with model: {model}")

    def generate(
        self,
        messages: List[Dict[str, Any]],
        temperature: float = 0.7,
        max_tokens: int = 512,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate a response from the LLM.

        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens in response

        Returns:
            Dict with 'text', 'usage', 'finish_reason'
        """
        logger.info(f"Sending request to Nebius LLM ({len(messages)} messages)")

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )

            # Debug: log the full response structure
            logger.debug(f"Raw response: {response}")

            choice = response.choices[0]
            finish = getattr(choice, "finish_reason", None) or "unknown"
            msg = choice.message
            raw_text = getattr(msg, "content", None)

            # content can be None if the model rejects the prompt
            if raw_text is None:
                # Try to get any error/rejection info from the response
                refusal = getattr(msg, "refusal", None)
                logger.warning(
                    f"LLM returned None content. "
                    f"finish_reason={finish}, "
                    f"refusal={refusal}, "
                    f"model={self.model}"
                )
                if refusal:
                    text = f"Je ne peux pas repondre a cela. ({refusal})"
                else:
                    text = (
                        "Je suis desole, je n'ai pas pu traiter votre message. "
                        "Pouvez-vous reformuler ?"
                    )
            else:
                text = raw_text.strip() if isinstance(raw_text, str) else str(raw_text)

            usage_info = {}
            if response.usage:
                usage_info = {
                    "prompt_tokens": getattr(response.usage, "prompt_tokens", 0),
                    "completion_tokens": getattr(response.usage, "completion_tokens", 0),
                    "total_tokens": getattr(response.usage, "total_tokens", 0),
                }

            result = {
                "text": text,
                "finish_reason": finish,
                "usage": usage_info,
            }

            self._last_usage = usage_info
            logger.info(
                f"Response: {usage_info.get('total_tokens', 0)} tokens, "
                f"finish={finish}, chars={len(text)}"
            )

            return result

        except Exception as e:
            logger.error(f"Error calling Nebius API: {e}", exc_info=True)
            raise

    def generate_with_history(
        self,
        system_prompt: str,
        user_message: str,
        history: Optional[List[Dict[str, str]]] = None,
        **kwargs
    ) -> str:
        """
        Generate response with system prompt, history, and current user message.
        """
        messages = [{"role": "system", "content": system_prompt}]

        if history:
            messages.extend(history)

        messages.append({
            "role": "user",
            "content": user_message
        })

        result = self.generate(messages, **kwargs)
        return result["text"]

    @property
    def last_usage(self) -> Optional[Dict[str, int]]:
        """Get token usage from last request."""
        return self._last_usage
