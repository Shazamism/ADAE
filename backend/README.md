# ADAE Backend

Flask-based backend for the AI Learning Platform.

## Features
- **Visual Concept Decomposer**: Breaks topics into Intuition -> Visuals -> Math (Ollama).
- **Animation Engine**: Generates/Retrieves Manim animations.
- **RAG Engine**: Vector search for AI/ML content (ChromaDB).
- **Speech Service**: Whisper STT & Text-to-Speech.
- **Attendance**: IP-based geolocation.

## Setup

1. **Install Requirements**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Local Services**:
   - **Ollama**: Install and pull a model (e.g., `ollama pull mistral`).
   - **FFmpeg**: Required for Whisper and Manim.
   - **Manim**: Install system dependencies if generating real animations.

3. **Run Server**:
   ```bash
   python app.py
   ```

## Endpoints

- `POST /api/decompose`: {"topic": "Gradient Descent"} -> Returns Concept + Video URL
- `POST /api/transcribe`: Upload Audio File -> Returns Text
- `POST /api/speak`: {"text": "Hello"} -> Returns Audio URL
- `POST /api/rag`: {"query": "What is CNN?"} -> Returns relevant docs
- `POST /api/attendance`: {"user_id": "123"} -> Marks location
