"""Tests for TTS utilities."""
import pytest, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
from tts.voice_utils import normalize_text, split_into_sentences, estimate_duration

class TestVoice:
    def test_normalize(self):
        r = normalize_text("Hello *world* _test_")
        assert r == "Hello world test"
    def test_split(self):
        s = split_into_sentences("A. B? C!")
        assert len(s) == 3
    def test_duration(self):
        d = estimate_duration("a b c d e", 150)
        assert d == pytest.approx(2.0, rel=0.2)