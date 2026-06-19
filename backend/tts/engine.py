"""
TTS Engine - Text-to-Speech using Hugging Face models.
"""
import os
import io
import base64
import logging
from typing import Optional, Dict, Any
import numpy as np

logger = logging.getLogger(__name__)


class TTSEngine:
    """Text-to-Speech engine using Hugging Face models."""

    def __init__(self, model_name: Optional[str] = None, device: Optional[str] = None):
        self.model_name = model_name or os.getenv(
            "TTS_MODEL_NAME",
            "suno/bark-small"
        )
        self.device = device
        self.pipeline = None
        self._loaded = False

        # Language-specific model mapping
        self.lang_models = {
            "fr": self.model_name,
            "en": self.model_name,
        }

    def load(self):
        """Load the TTS model."""
        if self._loaded:
            return
        logger.info(f"Loading TTS model: {self.model_name}")
        from transformers import pipeline
        kwargs = {}
        if self.device:
            kwargs["device"] = self.device
        self.pipeline = pipeline(
            "text-to-speech",
            model=self.model_name,
            **kwargs
        )
        self._loaded = True
        logger.info("TTS model loaded successfully.")

    def synthesize(self, text: str, language: str = "fr") -> Dict[str, Any]:
        """
        Synthesize speech from text.

        Args:
            text: Text to convert to speech
            language: Language code ('fr' or 'en')

        Returns:
            Dict with 'audio' (numpy array), 'sampling_rate' (int)
        """
        if not self._loaded:
            self.load()

        logger.info(f"Synthesizing speech for: {text[:50]}... ({language})")

        try:
            forward_params = {}
            if self.model_name and "bark" in self.model_name.lower():
                # Bark-specific parameters
                speaker_map = {"fr": "v2/fr_speaker_0", "en": "v2/en_speaker_6"}
                forward_params["speaker_id"] = speaker_map.get(language, "v2/en_speaker_6")

            result = self.pipeline(text, forward_params=forward_params)

            audio = result["audio"]
            sampling_rate = result["sampling_rate"]

            logger.info(f"Speech generated ({len(audio)} samples at {sampling_rate}Hz)")

            return {
                "audio": audio,
                "sampling_rate": sampling_rate
            }
        except Exception as e:
            logger.error(f"TTS synthesis failed: {e}")
            raise

    def synthesize_to_base64(self, text: str, language: str = "fr") -> Dict[str, Any]:
        """
        Synthesize speech and return as base64-encoded audio.

        Returns:
            Dict with 'audio_base64', 'sample_rate'
        """
        result = self.synthesize(text, language)

        # Convert numpy array to WAV bytes
        import soundfile as sf
        with io.BytesIO() as buf:
            sf.write(buf, result["audio"], result["sampling_rate"], format="WAV")
            audio_bytes = buf.getvalue()

        audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")

        return {
            "audio_base64": audio_base64,
            "sample_rate": result["sampling_rate"]
        }

    def unload(self):
        """Free memory."""
        if self.pipeline is not None:
            del self.pipeline
            self.pipeline = None
            self._loaded = False
            import gc
            gc.collect()
            logger.info("TTS model unloaded.")

    @property
    def is_loaded(self) -> bool:
        return self._loaded
