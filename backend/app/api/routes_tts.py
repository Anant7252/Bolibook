import logging
from fastapi import APIRouter, Response, HTTPException
from pydantic import BaseModel, Field
from ..services.tts_service import tts_service

router = APIRouter(prefix="/tts", tags=["Text-to-Speech Voice Feedback"])
logger = logging.getLogger("bolibook.api.tts")

class TTSRequest(BaseModel):
    text: str = Field(..., description="Hindi/Hinglish text to synthesize into speech")
    voice: str = Field("hi-IN-SwaraNeural", description="Edge TTS voice code")

@router.post("/speak")
async def text_to_speech_endpoint(req: TTSRequest):
    """
    Synthesizes natural Hindi voice for BoliBook audio feedback.
    Returns audio/mpeg stream directly playable in browser.
    """
    if not req.text or not req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    audio_bytes = await tts_service.text_to_speech_bytes(req.text, req.voice)
    if not audio_bytes:
        raise HTTPException(status_code=500, detail="Voice synthesis failed.")

    return Response(content=audio_bytes, media_type="audio/mpeg")
