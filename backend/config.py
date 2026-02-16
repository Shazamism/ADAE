import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev_secret_key')
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/adae_db')
    OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
    GENERATED_MEDIA_FOLDER = os.path.join(os.getcwd(), 'generated')
    STATIC_FOLDER = os.path.join(os.getcwd(), 'static')

    # Ensure directories exist
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(GENERATED_MEDIA_FOLDER, exist_ok=True)
    os.makedirs(STATIC_FOLDER, exist_ok=True)
