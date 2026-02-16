import whisper
import os
import logging
from config import Config

class STTService:
    def __init__(self):
        # Load small model by default for speed, can be 'base' or 'medium'
        try:
            logging.info("Loading Whisper model...")
            self.model = whisper.load_model("base")
            logging.info("Whisper model loaded.")
        except Exception as e:
            logging.error(f"Failed to load Whisper model: {e}")
            self.model = None

    def transcribe(self, audio_path):
        """
        Transcribes the audio file at the given path.
        """
        if not self.model:
            return {"error": "STT Model not loaded"}
            
        try:
            result = self.model.transcribe(audio_path)
            return {"text": result["text"]}
        except Exception as e:
            logging.error(f"Transcription error: {e}")
            return {"error": str(e)}

stt_service = STTService()
