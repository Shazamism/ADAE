import os
import logging
import asyncio
import uuid
import edge_tts
from config import Config

class TTSService:
    def __init__(self):
        # Ensure static folder exists for serving files
        # Use path relative to this file: services/../static -> backend/static
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.output_folder = os.path.join(base_dir, 'static')
        os.makedirs(self.output_folder, exist_ok=True)
        # Default voice
        self.voice = "en-GB-RyanNeural"

    async def _generate_audio_async(self, text, output_file):
        """Async helper to generate audio"""
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(output_file)

    def speak(self, text, emotion="neutral"):
        """
        Converts text to speech using edge-tts.
        Returns the URL path to the generated file.
        """
        logging.info(f"TTS Request: {text} [{emotion}]")
        
        try:
            # Generate unique filename
            filename = f"speech_{uuid.uuid4().hex}.mp3"
            output_path = os.path.join(self.output_folder, filename)
            
            # Run async function synchronously
            asyncio.run(self._generate_audio_async(text, output_path))
            
            # Verify file creation
            if os.path.exists(output_path):
                # Return URL relative to Flask static serving
                return {
                    "audio_url": f"/static/{filename}",
                    "duration": 0 # We could get actual duration if needed
                }
            else:
                logging.error("TTS File not created")
                return {"error": "File generation failed"}
                
        except Exception as e:
            logging.error(f"TTS Error: {e}")
            return {"error": str(e)}

tts_service = TTSService()
