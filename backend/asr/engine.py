"""
ASR Engine - NVIDIA Nemotron ASR via NeMo (runs locally).
"""
import os
import logging
import numpy as np

logger = logging.getLogger(__name__)


class ASREngine:
    """Speech-to-Text using Nemotron 3.5 ASR 0.6B (NeMo .nemo format)."""

    def __init__(self, model_name=None, device=None):
        self.hf_model_id = model_name or os.getenv(
            "ASR_MODEL_NAME",
            "nvidia/nemotron-3.5-asr-streaming-0.6b"
        )
        self.device = device or ("cuda" if self._cuda() else "cpu")
        self.model = None
        self._loaded = False

    def _cuda(self):
        try:
            import torch
            return torch.cuda.is_available()
        except ImportError:
            return False

    def load(self):
        """Load the Nemotron ASR model via NeMo."""
        if self._loaded:
            return

        logger.info(f"Loading NeMo ASR model: {self.hf_model_id} on {self.device}")
        import nemo.collections.asr as nemo_asr

        # NeMo can load directly from HuggingFace Hub or local .nemo file
        self.model = nemo_asr.models.EncDecRNNTBPEModel.from_pretrained(
            model_name=self.hf_model_id,
            map_location=self.device,
        )
        self._loaded = True
        logger.info("Nemotron ASR model loaded successfully.")

    def transcribe(self, audio_path: str, **kwargs):
        """Transcribe an audio file to text."""
        if not self._loaded:
            self.load()

        logger.info(f"Transcribing: {audio_path}")
        import soundfile as sf
        audio, sr = sf.read(str(audio_path))
        if len(audio.shape) > 1:
            audio = audio.mean(axis=1)

        # NeMo expects 16kHz mono
        if sr != 16000:
            import librosa
            audio = librosa.resample(audio, orig_sr=sr, target_sr=16000)

        transcription = self.model.transcribe([audio])[0]
        text = transcription.strip()
        logger.info(f"Transcription: {text[:100]}...")

        return {
            "text": text,
            "language": self._detect_lang(text),
            "confidence": 0.85,
            "chunks": [],
        }

    def transcribe_array(self, audio_array: np.ndarray, sample_rate: int = 16000):
        """Transcribe from numpy array."""
        if not self._loaded:
            self.load()

        if sample_rate != 16000:
            import librosa
            audio_array = librosa.resample(audio_array, orig_sr=sample_rate, target_sr=16000)

        transcription = self.model.transcribe([audio_array])[0]
        text = transcription.strip()

        return {
            "text": text,
            "language": self._detect_lang(text),
            "confidence": 0.85,
            "chunks": [],
        }

    def _detect_lang(self, text: str) -> str:
        if not text:
            return "unknown"
        french_chars = set("éèêëàâäùûüôöîïçÉÈÊËÀÂÄÙÛÜÔÖÎÏÇ")
        french_words = ["bonjour","salut","comment","aller","merci","stresse",
                        "travail","probleme","pourquoi","tres","avec","dans",
                        "sur","mais","donc","quand","bien","faire","voir"]
        txt = text.lower().split()
        fr_accents = sum(1 for c in text if c in french_chars)
        fr_words = sum(1 for w in txt if w in french_words)
        return "fr" if (fr_accents > 0 or fr_words > 0) else "en"

    def unload(self):
        if self.model is not None:
            del self.model
            self.model = None
            self._loaded = False
            import gc
            gc.collect()
            logger.info("ASR model unloaded.")

    @property
    def is_loaded(self):
        return self._loaded
