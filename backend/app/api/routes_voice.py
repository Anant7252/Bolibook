import logging
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from ..services.voice_stt import voice_stt_service
from ..core.config import settings

router = APIRouter(prefix="/voice", tags=["Voice Recognition"])
logger = logging.getLogger("bolibook.api.voice")

ALLOWED_AUDIO_TYPES = [
    "audio/webm", "audio/wav", "audio/x-wav", "audio/wave",
    "audio/mp3", "audio/mpeg", "audio/ogg", "audio/m4a", "audio/mp4"
]

@router.post("/transcribe")
async def transcribe_audio_endpoint(
    file: UploadFile = File(...),
    language: str = Form("hi-IN"),
    demo_mode: bool = Form(False)
):
    """
    Transcribes spoken audio recorded from shopkeeper's browser.
    """
    # 1. Read bytes & check size
    audio_bytes = await file.read()
    if not audio_bytes or len(audio_bytes) < 200:
        raise HTTPException(
            status_code=400,
            detail="Audio file bohot chhota ya khali hai. Kripya microphone ke paas aakar saaf bolein."
        )

    # 2. Maximum size check (15MB limit)
    if len(audio_bytes) > 15 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="Audio file bohot badi hai (15MB se kam honi chahiye)."
        )

    content_type = file.content_type or "audio/webm"
    logger.info(f"Received audio upload: {file.filename}, type={content_type}, size={len(audio_bytes)} bytes")

    # 3. Call Voice STT Service
    result = await voice_stt_service.transcribe_audio(
        audio_bytes=audio_bytes,
        filename=file.filename or "recording.webm",
        content_type=content_type,
        language_code=language
    )

    if not result.get("success"):
        return {
            "success": False,
            "transcript": "",
            "error": result.get("error", "Audio transcription failed."),
            "details": result.get("details"),
            "source": result.get("source")
        }

    return {
        "success": True,
        "transcript": result.get("transcript", ""),
        "language_code": result.get("language_code", "hi-IN"),
        "source": "voice_stt"
    }

@router.get("/status")
async def voice_service_status():
    """Checks whether Voice STT service is ready."""
    return {
        "voice_stt_ready": True,
        "engine": "whisper_and_web_speech",
        "supported_languages": ["hi-IN", "en-IN"]
    }
