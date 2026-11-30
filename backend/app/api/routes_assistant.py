import logging
from fastapi import APIRouter, HTTPException
from ..schemas.assistant import AssistantProcessRequest, AssistantProcessResponse
from ..services.gemini_service import gemini_service

router = APIRouter(prefix="/assistant", tags=["AI Assistant"])
logger = logging.getLogger("bolibook.api.assistant")

@router.post("/process", response_model=AssistantProcessResponse)
async def process_transcript_endpoint(request: AssistantProcessRequest):
    """
    Understands voice transcript or text command, extracts structured transactions,
    detects ambiguity, asks clarification questions, and provides conversational Hindi response.
    """
    if not request.text or not request.text.strip():
        raise HTTPException(status_code=400, detail="Text command cannot be empty.")
    
    try:
        response = await gemini_service.process_text(request)
        return response
    except Exception as e:
        logger.error(f"Assistant processing error: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"AI processing me samasya aayi: {str(e)}"
        )

@router.get("/status")
async def assistant_status():
    """Checks Gemini service configuration status."""
    return {
        "gemini_configured": gemini_service.is_configured(),
        "model": gemini_service.model
    }
