"""
Summarizer - Interface with Hugging Face summarization model.
"""
import os
import logging

logger = logging.getLogger(__name__)


class Summarizer:
    """Text summarization using Hugging Face models."""

    def __init__(self, model_name=None, device=None):
        self.model_name = model_name or os.getenv(
            "SUMMARIZER_MODEL_NAME",
            "facebook/bart-large-cnn"
        )
        self.device = device
        self.pipeline = None
        self._loaded = False

    def load(self):
        if self._loaded:
            return
        logger.info(f"Loading summarizer model: {self.model_name}")
        from transformers import pipeline
        device_kw = {}
        if self.device:
            device_kw["device"] = self.device
        self.pipeline = pipeline("summarization", model=self.model_name, **device_kw)
        self._loaded = True
        logger.info("Summarizer loaded successfully.")

    def summarize(self, text, max_length=130, min_length=30):
        if not self._loaded:
            self.load()
        words = text.split()
        if len(words) < 50:
            return text
        try:
            result = self.pipeline(text, max_length=max_length, min_length=min_length, do_sample=False)
            summary = result[0]["summary_text"].strip()
            logger.info(f"Summary generated ({len(summary)} chars)")
            return summary
        except Exception as e:
            logger.error(f"Summarization failed: {e}")
            return " ".join(words[:100]) + "..."

    def summarize_conversation(self, messages):
        lines = []
        for m in messages:
            lines.append(m["role"] + ": " + m["content"])
        conversation_text = "\n".join(lines)
        return self.summarize(conversation_text, max_length=200, min_length=50)

    def unload(self):
        if self.pipeline is not None:
            del self.pipeline
            self.pipeline = None
            self._loaded = False
            import gc
            gc.collect()
            logger.info("Summarizer unloaded.")

    @property
    def is_loaded(self):
        return self._loaded
