# Chat API routes - PoC: ASR + LLM only (no auth, no memory)
"""Annys chat endpoints."""
import logging
from fastapi import APIRouter, UploadFile, File, Form, HTTPException

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/voice")
async def chat_voice(
    audio: UploadFile = File(...),
):
    """Audio -> ASR -> LLM -> response. No memory, no auth."""
    try:
        from asr.engine import ASREngine
        from asr.audio_utils import save_temp_audio
        from llm.nebius_client import NebiusLLMClient
        from llm.prompts import get_system_prompt

        audio_bytes = await audio.read()
        temp_path = save_temp_audio(audio_bytes)

        asr = ASREngine()
        transcription = asr.transcribe(temp_path)
        patient_text = transcription["text"]

        if not patient_text:
            raise HTTPException(status_code=400, detail="Could not transcribe audio")

        lang = transcription.get("language", "fr")
        system_prompt = get_system_prompt(lang)

        llm = NebiusLLMClient()
        llm_response = llm.generate_with_history(
            system_prompt=system_prompt,
            user_message=patient_text,
        )

        return {
            "patient_text": patient_text,
            "assistant_text": llm_response,
            "language": lang,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice chat error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/text")
async def chat_text(
    text: str = Form(...),
):
    """Text -> LLM -> response. No memory, no auth."""
    try:
        from llm.nebius_client import NebiusLLMClient
        from llm.prompts import get_system_prompt
        from llm.response_parser import detect_urgency, extract_emotion

        lang = "fr"
        system_prompt = get_system_prompt(lang)

        llm = NebiusLLMClient()
        llm_response = llm.generate_with_history(
            system_prompt=system_prompt,
            user_message=text,
        )

        emotion = extract_emotion(text)
        is_urgent = detect_urgency(text)

        return {
            "patient_text": text,
            "assistant_text": llm_response,
            "emotion_detected": emotion,
            "urgency_detected": is_urgent,
            "language": lang,
        }

    except Exception as e:
        logger.error(f"Text chat error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
