"""Tests for memory store."""
import pytest, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
from memory.store import MemoryStore
from memory.context_builder import ContextBuilder

@pytest.fixture
def memory():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        db = tmp.name
    s = MemoryStore(db)
    yield s
    os.unlink(db)

class TestMemory:
    def test_user(self, memory):
        u = memory.get_or_create_user("u1", "fr")
        assert u["id"] == "u1"
    def test_session(self, memory):
        memory.get_or_create_user("u1")
        sid = memory.create_session("u1")
        assert sid is not None
        assert len(sid) > 0
    def test_messages(self, memory):
        memory.get_or_create_user("u1")
        sid = memory.create_session("u1")
        memory.add_message(sid, "patient", "Bonjour")
        memory.add_message(sid, "assistant", "Bonjour")
        ctx = memory.get_recent_context(sid)
        assert len(ctx) == 2
    def test_summary(self, memory):
        memory.get_or_create_user("u1")
        sid = memory.create_session("u1")
        memory.update_session_summary(sid, "Patient stresse")
        assert memory.get_session_summary(sid) == "Patient stresse"

class TestContext:
    def test_empty(self):
        c = ContextBuilder()
        s, r = c.build_context("Hi", [], [], "fr")
        assert "Aucun" in s
    def test_with_history(self):
        c = ContextBuilder()
        h = [{"role": "user", "content": "Bonjour"}]
        s, r = c.build_context("test", h, ["sum1"])
        assert "sum1" in s
        assert "Bonjour" in r