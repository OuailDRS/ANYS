"""Tests for LLM components."""
import pytest, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
from llm.prompts import get_system_prompt
from llm.response_parser import parse_response, detect_urgency, extract_emotion

class TestPrompts:
    def test_prompt_fr(self):
        p = get_system_prompt("fr")
        assert "Annys" in p
    def test_prompt_en(self):
        p = get_system_prompt("en")
        assert "Annys" in p

class TestParser:
    def test_parse(self):
        r = parse_response("  Hello  ")
        assert r["text"] == "Hello"
    def test_urgency(self):
        assert detect_urgency("Je veux me suicider") == True
        assert detect_urgency("I want to kill myself") == True
        assert detect_urgency("Je suis stresse") == False
    def test_emotion(self):
        assert extract_emotion("Je suis stresse") == "anxiety"
        assert extract_emotion("Je suis triste") == "sadness"
        assert extract_emotion("Je suis heureux") == "joy"
        assert extract_emotion("Il fait beau") == "neutral"