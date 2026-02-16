# ADAE: Visual-First AI Learning Platform

ADAE is a next-gen learning platform that uses a 3D Avatar, Local LLMs, and Visual Metaphors to teach AI/ML concepts effectively.

## 🚀 Features

### 1. Visual-First Teaching (Concept Decomposer)
- Breaks complex topics (e.g., Backpropagation) into three layers:
  1. **Intuition**: Simple analogies (Water flowing in pipes).
  2. **Visuals**: Generates animation scripts (Manim).
  3. **Math**: Formal equations only after intuition is built.
- Powered by **Ollama (Mistral)** locally.

### 2. Adaptive Learning Engine
- **Profile Memory**: Remembers if you prefer Visuals or Math.
- **Pace Adaptation**: Adjusts speed based on feedback.
- **Retention Hooks**: "Ready to master the math behind gradients?"

### 3. Gamification & Curriculum
- **XP System**: Earn XP for completing concepts.
- **Concept Tree**: Unlock paths: ML Intro -> Linear Regression -> Neural Nets.

### 4. Interactive 3D Avatar (Unity)
- **Lip-Sync**: Real-time voice synchronization.
- **Emotions**: Transitions between Tutor (Friendly) and Challenger (Strict) modes.
- **Voice-to-Voice**: Speak to the avatar using Whisper STT and custom TTS.

### 5. Floating Desktop Widget (Electron)
- Always-on-top assistant.
- Click to summon the main learning environment.

---

## 🛠️ Installation & Setup

### Prerequisites
- **Python 3.10+**
- **Node.js & npm**
- **Unity 2022.3+**
- **Ollama** (running `ollama serve`)

### 1. Backend (Flask + AI)
```bash
cd backend
pip install -r requirements.txt
python app.py
```
*Server runs at `http://localhost:5000`*

### 2. Floating Widget
```bash
cd widget
npm install
npm start
```

### 3. Unity Frontend
- Open `unity_project` in Unity Hub.
- Open `SampleScene`.
- Ensure the `APIClient` URL points to localhost:5000.
- Press Play.

---

## 🧠 System Architecture

- **Context Awareness**: The `LearningEngine` tracks every interaction.
- **RAG**: ChromaDB stores 100+ AI definitions for instant lookup.
- **Animation**: Manim scripts are generated on the fly (WIP).

## 📝 Future Roadmap
- [ ] Full Hume.ai Voice Integration.
- [ ] WebGL export for browser-based learning.
- [ ] Multi-user classrooms with VR support.
