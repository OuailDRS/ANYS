"""
Annys Backend - PoC (ASR + LLM only, no TTS / no summarization).
"""
import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("annys")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=" * 50)
    logger.info("  Annys PoC - Starting up...")
    logger.info("  Pipeline: Audio -> ASR (Nemotron) -> LLM (Nebius)")
    logger.info("=" * 50)

    api_key = os.environ.get("NEBIUS_API_KEY", "")
    if not api_key or api_key == "votre_cle_api_ici":
        logger.warning("NEBIUS_API_KEY not configured! LLM calls will fail.")
    else:
        logger.info("NEBIUS_API_KEY configured.")

    try:
        from database.connection import init_db
        init_db()
        logger.info("Database initialized.")
    except Exception as e:
        logger.warning(f"Database init: {e}")

    yield
    logger.info("Annys shutting down.")


app = FastAPI(
    title="Annys - PoC Assistant Bien-etre",
    description="API PoC : ASR (Nemotron) + LLM (Nebius). Francais / English.",
    version="0.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from api.chat import router as chat_router

app.include_router(chat_router)


@app.get("/")
async def root():
    return {
        "service": "Annys PoC",
        "version": "0.1.0",
        "pipeline": "Audio -> ASR (Nemotron) -> LLM (Nebius)",
        "endpoints": [
            "/health",
            "/api/chat/voice",
            "/api/chat/text",
        ]
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "annys-poc",
        "llm_configured": bool(
            os.environ.get("NEBIUS_API_KEY", "")
            and os.environ["NEBIUS_API_KEY"] != "votre_cle_api_ici"
        ),
    }


if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("main:app", host=host, port=port, reload=True)
