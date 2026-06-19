# CLAUDE.md -- Annys Proof of Concept

## What this project is

Annys is a PoC voice assistant for mental well-being.
A patient speaks (French or English). Pipeline:

```
Audio -> ASR (NVIDIA Nemotron 3.5 ASR 0.6B) -> Transcription
     -> LLM (Nebius: Nemotron-3-Nano-Omni)  -> Response
```

The LLM listens to the user's story, detects negative patterns,
and responds with warmth and constructive reframing. It does NOT give
medical diagnoses. If it detects suicidal ideation, it immediately
recommends emergency hotlines.

**This PoC does NOT include:** TTS (text-to-speech) or summarization.

## How to run

### Backend

```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Server on http://localhost:8765. Set NEBIUS_API_KEY in backend/.env.

### Frontend

```bash
cd frontend
npm run dev
```

Opens on http://localhost:5173. Vite proxies /api/* to port 8000.

### Tests

```bash
cd backend
python -m pytest ../tests/ -v
```

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | / | Service info |
| GET | /health | Health check + LLM key status |
| POST | /api/chat/voice | Audio file -> ASR -> LLM -> text response |
| POST | /api/chat/text | Text -> LLM -> text response |
| GET | /api/memory/history | Conversation history |
| DELETE | /api/memory/session | Delete a session |

### POST /api/chat/voice

```bash
curl -X POST http://localhost:8765/api/chat/voice -F audio=@recording.wav -F user_id=p1
```

Returns: { session_id, user_id, patient_text, assistant_text, language }

### POST /api/chat/text

```bash
curl -X POST http://localhost:8765/api/chat/text -F user_id=p1 -F text=Bonjour
```

Returns: { session_id, patient_text, assistant_text, emotion_detected, urgency_detected }

## Project structure

```
backend/
  main.py                    FastAPI entry point
  api/chat.py                POST /api/chat/voice, /api/chat/text
  api/memory.py              GET /api/memory/history
  asr/engine.py              ASREngine: NVIDIA Nemotron wrapper
  asr/audio_utils.py         WAV read/write, resample, normalize
  llm/nebius_client.py       NebiusLLMClient: OpenAI-compatible API client
  llm/prompts.py             System prompts (FR + EN) for well-being
  llm/response_parser.py     Urgency detection, emotion extraction
  memory/store.py            MemoryStore: SQLite CRUD for sessions/messages
  memory/context_builder.py  ContextBuilder: formats history for LLM prompt
  memory/summarizer.py       (NOT USED in PoC)
  tts/                       (NOT USED in PoC)
  models/                    Pydantic schemas
  database/connection.py     SQLite connection + init_db()
  database/schema.sql        Tables: users, sessions, messages

frontend/                    React 19 + Vite + TypeScript

tests/                       4 test files, 18 tests (all passing)
```

## Import conventions

All backend code runs from the backend/ directory. Imports are flat:

```python
from asr.engine import ASREngine          # not "backend.asr.engine"
from memory.store import MemoryStore
from llm.nebius_client import NebiusLLMClient
from database.connection import get_connection
```

## Key design decisions

1. **Lazy model loading** - HF models download + load on first .load() call.
2. **Session-based memory** - Each conversation is a session in SQLite.
3. **Context window = 10** - Only last 10 messages sent to LLM.
4. **French-first** - Language detection via accents + common words.
5. **No TTS in PoC** - Assistant returns text only.
6. **No summarizer in PoC** - History stored raw, not summarized.
7. **Safety-first prompts** - No diagnosis, urgency detection, end with hope.

## Environment variables (backend/.env)

```
NEBIUS_API_KEY=sk-...         # REQUIRED for LLM
HOST=0.0.0.0
PORT=8765
ASR_MODEL_NAME=nvidia/nemotron-3.5-asr-streaming-0.6b
MEMORY_DB_PATH=./data/memory.db
MAX_CONTEXT_MESSAGES=10
```

## Troubleshooting

- **Server won't start**: Run from backend/ directory.
- **LLM calls fail**: Set NEBIUS_API_KEY in backend/.env.
- **ASR model missing**: Downloads on first use (~1.2 GB). Wait for it.
- **Database corrupt**: Delete backend/data/memory.db - auto-creates.
- **Port busy**: Change PORT in .env or use --port 8001.
- **Import errors**: sys.path includes project root (main.py does this).

## Adding a new API route

1. Create file in backend/api/ (e.g., therapy.py)
2. Define: router = APIRouter(prefix="/api/therapy", tags=["therapy"])
3. Add endpoints with @router.get(...) or @router.post(...)
4. Import in main.py: app.include_router(router)
