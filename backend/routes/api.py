from flask import Blueprint, jsonify, request
import os
from config import Config
from services.llm_service import llm_service

api_bp = Blueprint('api', __name__)

@api_bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "service": "ADAE Backend"}), 200

@api_bp.route('/transcribe', methods=['POST'])
def transcribe_audio():
    from services.stt_service import stt_service
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    # Save temp file
    temp_path = os.path.join(Config.UPLOAD_FOLDER, file.filename)
    file.save(temp_path)

    result = stt_service.transcribe(temp_path)
    # Cleanup?
    # os.remove(temp_path)
    return jsonify(result)

@api_bp.route('/speak', methods=['POST'])
def generate_speech():
    from services.tts_service import tts_service
    data = request.json
    text = data.get('text')
    emotion = data.get('emotion', 'neutral')

    result = tts_service.speak(text, emotion)
    return jsonify(result)

@api_bp.route('/rag', methods=['POST'])
def rag_search():
    from services.rag_service import rag_service
    data = request.json
    query = data.get('query')
    if not query:
        return jsonify({"error": "Query is required"}), 400

    documents = rag_service.query(query)
    return jsonify({"results": documents})

@api_bp.route('/attendance', methods=['POST'])
def mark_attendance():
    from services.attendance_service import attendance_service
    data = request.json
    user_id = data.get('user_id')
    if not user_id:
        return jsonify({"error": "User ID is required"}), 400

    record = attendance_service.mark_attendance(user_id)
    return jsonify({"message": "Attendance marked", "record": record})

    return jsonify({"message": "Attendance marked", "record": record})

@api_bp.route('/feedback', methods=['POST'])
def submit_feedback():
    from services.learning_engine import learning_engine
    data = request.json
    user_id = data.get('user_id', 'default_user')
    topic = data.get('topic')
    rating = data.get('rating') # 1-5
    feedback_type = data.get('type') # too_much_math, etc.

    updated_profile = learning_engine.update_feedback(user_id, topic, rating, feedback_type)
    return jsonify({"message": "Profile updated", "profile": updated_profile})

@api_bp.route('/profile', methods=['GET'])
def get_profile():
    from services.learning_engine import learning_engine
    user_id = request.args.get('user_id', 'default_user')
    hook = learning_engine.get_retention_hook(user_id)
    profile = learning_engine.get_user_profile(user_id)
    return jsonify({"profile": profile, "retention_hook": hook})

    profile = learning_engine.get_user_profile(user_id)
    return jsonify({"profile": profile, "retention_hook": hook})

@api_bp.route('/curriculum', methods=['GET'])
def get_curriculum():
    from services.learning_engine import learning_engine
    user_id = request.args.get('user_id', 'default_user')
    data = learning_engine.get_curriculum(user_id)
    return jsonify(data)

@api_bp.route('/decompose', methods=['POST'])
def decompose_concept():
    """
    Main endpoint for the 'Visual-First' learning flow.
    Input: { "topic": "Gradient Descent", "level": "Beginner" }
    Output: JSON with intuition, visuals, animation_url, etc.
    """
    from services.animation_engine import animation_engine
    from services.learning_engine import learning_engine
    data = request.json
    topic = data.get('topic')
    level = data.get('level', 'Beginner')
    user_id = data.get('user_id', 'default_user')

    if not topic:
        return jsonify({"error": "Topic is required"}), 400

    # 1. Decompose Concept via LLM
    concept_data = llm_service.decompose_concept(topic, level)

    # 2. Generate Animation (if script provided)
    animation_script = concept_data.get('animation_script')
    video_result = animation_engine.generate_animation(animation_script)

    # 3. Record the topic in user's progress
    learning_engine.update_feedback(user_id, topic, 5, 'accepted')  # Assuming positive feedback for decomposition

    # 4. Merge results
    response = {
        **concept_data,
        "video_url": video_result.get('video_url')
    }

    return jsonify(response), 200

@api_bp.route('/tutor', methods=['POST'])
def tutor_chat():
    from services.learning_engine import learning_engine
    from services.tts_service import tts_service
    data = request.json
    user_message = data.get('message')
    user_id = data.get('user_id', 'default_user')
    chat_result = learning_engine.chat(user_id, user_message, llm_service)

    # Handle both string responses and dict responses with animation
    if isinstance(chat_result, dict) and 'animation' in chat_result:
        response = chat_result['response']
        animation_data = chat_result['animation']
    else:
        response = chat_result
        animation_data = None

    # Generate TTS for the response
    audio_result = tts_service.speak(response, emotion='neutral')
    audio_url = audio_result.get('audio_url') if audio_result else None

    result = {"response": response, "audio_url": audio_url}
    if animation_data:
        result["animation"] = animation_data

    return jsonify(result)

@api_bp.route('/voice_chat', methods=['POST'])
def voice_chat():
    import logging
    from services.stt_service import stt_service
    from services.learning_engine import learning_engine
    from services.tts_service import tts_service

    logging.info("Voice chat request received")

    if 'file' not in request.files:
        logging.error("No file part in voice chat request")
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        logging.error("No selected file in voice chat request")
        return jsonify({"error": "No selected file"}), 400

    user_id = request.form.get('user_id', 'default_user')
    logging.info(f"Processing voice chat for user: {user_id}")

    # Save temp file
    temp_path = os.path.join(Config.UPLOAD_FOLDER, file.filename)
    file.save(temp_path)
    logging.info(f"Audio saved to: {temp_path}")

    # 1. Transcribe audio
    transcription_result = stt_service.transcribe(temp_path)
    if "error" in transcription_result:
        logging.error(f"Transcription failed: {transcription_result['error']}")
        return jsonify({"error": f"Transcription failed: {transcription_result['error']}"}), 500

    user_message = transcription_result.get('text', '').strip()
    logging.info(f"Transcribed message: '{user_message}'")
    if not user_message:
        logging.warning("No speech detected in audio")
        return jsonify({"error": "No speech detected"}), 400

    # 2. Generate AI response
    response = learning_engine.chat(user_id, user_message, llm_service)
    logging.info(f"AI response: '{response}'")

    # 3. Generate TTS for the response
    audio_result = tts_service.speak(response, emotion='neutral')
    if "error" in audio_result:
        logging.error(f"TTS failed: {audio_result['error']}")
        audio_url = None
    else:
        audio_url = audio_result.get('audio_url')
        logging.info(f"TTS audio URL: {audio_url}")

    # Cleanup temp file
    try:
        os.remove(temp_path)
    except:
        pass

    return jsonify({
        "transcription": user_message,
        "response": response,
        "audio_url": audio_url
    })

@api_bp.route('/check_calls', methods=['GET'])
def check_pending_calls():
    from services.learning_engine import learning_engine
    user_id = request.args.get('user_id', 'default_user')
    pending_calls = learning_engine.get_pending_calls(user_id)
    return jsonify({"pending_calls": len(pending_calls), "calls": pending_calls})

@api_bp.route('/mark_calls_read', methods=['POST'])
def mark_calls_read():
    from services.learning_engine import learning_engine
    user_id = request.json.get('user_id', 'default_user')
    learning_engine.mark_calls_as_read(user_id)
    return jsonify({"message": "Calls marked as read"})

@api_bp.route('/send_proactive_call', methods=['POST'])
def send_proactive_call():
    from services.learning_engine import learning_engine
    from services.llm_service import llm_service
    user_id = request.json.get('user_id', 'default_user')
    call_message = learning_engine.send_proactive_call_if_needed(user_id, llm_service)
    if call_message:
        return jsonify({"message": "Proactive call sent", "call_message": call_message})
    else:
        return jsonify({"message": "No call needed"})

@api_bp.route('/send_all_proactive_calls', methods=['POST'])
def send_all_proactive_calls():
    from services.learning_engine import learning_engine
    from services.llm_service import llm_service
    results = []
    # For demo, check default_user. In real app, iterate through all users
    user_ids = ['default_user']  # In production, get all user IDs from database
    for user_id in user_ids:
        call_message = learning_engine.send_proactive_call_if_needed(user_id, llm_service)
        if call_message:
            results.append({"user_id": user_id, "call_message": call_message})
    if results:
        return jsonify({"message": "Proactive calls sent", "results": results})
    else:
        return jsonify({"message": "No calls needed"})
