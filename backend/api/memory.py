"""Memory API routes (PoC: no auth, fixed user)."""
import logging
from fastapi import APIRouter, HTTPException, Query

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/memory", tags=["memory"])

_POC_USER = "poc_user"


@router.get("/history")
async def get_history(
    limit: int = Query(20, ge=1, le=100),
):
    """Get full conversation history."""
    try:
        from memory.store import MemoryStore
        memory = MemoryStore()
        sessions_data = memory.get_user_sessions(_POC_USER, limit)
        sessions = []
        for sess in sessions_data:
            sess["is_active"] = bool(sess["is_active"])
            msgs = memory.get_session_messages(sess["id"], limit=50)
            msgs.reverse()
            sess["messages"] = msgs
            sessions.append(sess)
        return {"sessions": sessions}
    except Exception as e:
        logger.error(f"History error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/session")
async def delete_session(
    session_id: str = Query(...),
):
    """Delete a session and its messages."""
    try:
        from memory.store import MemoryStore
        memory = MemoryStore()
        memory.delete_session(session_id)
        return {"deleted": True, "session_id": session_id}
    except Exception as e:
        logger.error(f"Delete error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
