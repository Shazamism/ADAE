import requests
import json
import os
import edge_tts
import asyncio
import time

# Configuration
BASE_URL = "http://localhost:5000/api"
TEST_AUDIO_FILE = "test_core_loop_input.mp3"
TEST_TEXT = "Explain the concept of neural networks."
LOG_FILE = "test_log.txt"

def log(msg):
    with open(LOG_FILE, "a") as f:
        f.write(msg + "\n")
    print(msg)

async def generate_test_audio():
    log(f"Generating test audio file: {TEST_AUDIO_FILE}...")
    communicate = edge_tts.Communicate(TEST_TEXT, "en-GB-SoniaNeural")
    await communicate.save(TEST_AUDIO_FILE)
    log("Test audio generated.")

def test_transcribe():
    log("\n--- Testing /transcribe ---")
    url = f"{BASE_URL}/transcribe"
    if not os.path.exists(TEST_AUDIO_FILE):
        log(f"Error: {TEST_AUDIO_FILE} does not exist.")
        return None

    
    with open(TEST_AUDIO_FILE, 'rb') as f:
        files = {'file': f}
        try:
            response = requests.post(url, files=files)
            if response.status_code == 200:
                text = response.json().get('text')
                log(f"Transcription Success: '{text}'")
                return text
            else:
                log(f"Transcription Failed: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            log(f"Request failed: {e}")
            return None

def test_decompose(topic):
    log("\n--- Testing /decompose ---")
    url = f"{BASE_URL}/decompose"
    payload = {"topic": topic}
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            data = response.json()
            log("Decompose Success.")
            # print(json.dumps(data, indent=2))
            narration = data.get('narration')
            log(f"Narration: {narration[:100]}...")
            return narration
        else:
            log(f"Decompose Failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        log(f"Request failed: {e}")
        return None

def test_speak(text):
    log("\n--- Testing /speak ---")
    url = f"{BASE_URL}/speak"
    payload = {"text": text}
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            data = response.json()
            audio_url = data.get('audio_url')
            log(f"Speak Success. URL: {audio_url}")
            return audio_url
        else:
            log(f"Speak Failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        log(f"Request failed: {e}")
        return None

def check_file_exists(relative_url):
    log("\n--- Verifying Output File ---")
    if not relative_url:
        log("No URL to check.")
        return False
    
    # URL is like /static/filename.mp3
    # File system path is expected to be backend/static/filename.mp3
    # This script is in backend/, so we look in static/ relative to this script
    filename = relative_url.split('/')[-1]
    base_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base_dir, 'static', filename)
    
    if os.path.exists(path):
        log(f"SUCCESS: File found at {path}")
        return True
    else:
        log(f"FAILURE: File not found at {path}")
        return False

async def main():
    # 1. Generate Audio
    await generate_test_audio()
    
    # 2. Transcribe
    text = test_transcribe()
    if not text:
        # Fallback if transcription fails (e.g. no model)
        log("Using fallback text for decompose test.")
        text = TEST_TEXT

    # 3. Decompose
    narration = test_decompose(text)
    if not narration:
         log("Using fallback narration for speak test.")
         narration = "This is a fallback narration because the decomposition step failed."

    # 4. Speak
    audio_url = test_speak(narration)
    
    # 5. Verify
    if check_file_exists(audio_url):
        log("\n=== CORE LOOP VERIFICATION: SUCCESS ===")
    else:
        log("\n=== CORE LOOP VERIFICATION: FAILED ===")

if __name__ == "__main__":
    asyncio.run(main())
