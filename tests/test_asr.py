"""Tests for ASR engine."""
import pytest, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import numpy as np
from asr.engine import ASREngine
from asr.audio_utils import resample_audio, normalize_audio, convert_array_to_bytes

class TestASREngine:
    def test_engine_init(self):
        e = ASREngine()
        assert e.model_name is not None
        assert not e.is_loaded
    def test_lang_detect(self):
        e = ASREngine()
        assert e._detect_language("Bonjour") == "fr"
        assert e._detect_language("Hello") == "en"

class TestAudioUtils:
    def test_resample(self):
        d = np.zeros(16000)
        r = resample_audio(d, 16000, 8000)
        assert len(r) == 8000
    def test_normalize(self):
        d = np.array([0.5, -0.5, 0.0])
        n = normalize_audio(d)
        assert float(np.max(np.abs(n))) <= 1.0