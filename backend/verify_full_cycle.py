import os
import time
from services.tts_service import tts_service
from services.stt_service import stt_service
from services.llm_service import llm_service

def test_full_cycle():
    print("=== Starting Full Cycle Verification ===")
    
    # Step 1: Generate Audio (Simulate User Speaking)
    print("\n[1] Generating Test Audio (Simulating User Input)...")
    test_text = "What is artificial intelligence?"
    tts_result = tts_service.speak(test_text)
    
    if "error" in tts_result:
        print(f"FATAL: Initial TTS failed: {tts_result['error']}")
        return

    # Extract audio path (remove /static/ prefix to get local path)
    # tts_result['audio_url'] is like "/static/file.mp3"
    audio_filename = tts_result['audio_url'].split('/')[-1]
    audio_path = os.path.join("static", audio_filename)
    
    if not os.path.exists(audio_path):
        print(f"FATAL: Audio file not found at {audio_path}")
        return
        
    print(f"Audio generated at: {audio_path}")

    # Step 2: Transcribe Audio (STT)
    print("\n[2] Transcribing Audio (STT)...")
    # Whisper might need FFMPEG
    stt_result = stt_service.transcribe(audio_path)
    
    if "error" in stt_result:
        print(f"FATAL: STT Failed: {stt_result['error']}")
        # Fallback for STT failure to continue testing other parts
        print("Continuing with mock text for remaining steps...")
        transcribed_text = test_text
    else:
        transcribed_text = stt_result['text']
        print(f"STT Result: '{transcribed_text}'")

    # Step 3: LLM Loop
    print("\n[3] Sending to LLM (Decomposer)...")
    try:
        # We use a mocked decompose call or the real one
        llm_response = llm_service.decompose_concept(transcribed_text, "Beginner")
        print(f"LLM Response Concept: {llm_response.get('concept')}")
        narration = llm_response.get('narration')
        print(f"LLM Narration: {narration[:50]}...")
    except Exception as e:
        print(f"FATAL: LLM Failed: {e}")
        narration = "This is a fallback narration because the LLM failed."

    # Step 4: Final TTS (Avatar Speaking)
    print("\n[4] Generating Final Response Audio (Avatar)...")
    final_tts = tts_service.speak(narration)
    
    if "error" in final_tts:
        print(f"FATAL: Final TTS failed: {final_tts['error']}")
    else:
        print(f"SUCCESS: Final Audio URL: {final_tts['audio_url']}")
        
    print("\n=== Verification Complete ===")

if __name__ == "__main__":
    test_full_cycle()
