import io
import logging
import edge_tts
from ..core.config import settings

logger = logging.getLogger("bolibook.tts")

class TTSService:
    def __init__(self, voice: str = "hi-IN-SwaraNeural"):
        self.voice = voice or settings.DEFAULT_TTS_VOICE

    async def text_to_speech_bytes(self, text: str, voice: str = None) -> bytes:
        """
        Synthesizes Hindi/Hinglish text into natural speech MP3 using Edge TTS.
        Free, fast, and high quality for Indian kirana shopkeeper voice feedback.
        """
        chosen_voice = voice or self.voice
        if not text or not text.strip():
            return b""
        
        try:
            communicate = edge_tts.Communicate(text.strip(), chosen_voice)
            audio_buffer = io.BytesIO()
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_buffer.write(chunk["data"])
            audio_buffer.seek(0)
            return audio_buffer.read()
        except Exception as e:
            logger.error(f"Edge TTS synthesis error: {e}")
            return b""

tts_service = TTSService()
