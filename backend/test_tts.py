from services.tts_service import tts_service
import os

def test_tts():
    print("Testing TTS Service...")
    text = "Hello, this is a test of the edge text to speech system."
    result = tts_service.speak(text)
    
    if "error" in result:
        print(f"FAILED: {result['error']}")
    else:
        print(f"SUCCESS: Audio generated at {result['audio_url']}")
        # Check if file actually exists
        # result['audio_url'] is like /static/filename.mp3
        filename = result['audio_url'].split('/')[-1]
        filepath = os.path.join("static", filename)
        if os.path.exists(filepath):
            print("File verified on disk.")
        else:
            print("File NOT found on disk.")

if __name__ == "__main__":
    test_tts()
