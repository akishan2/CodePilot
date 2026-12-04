
import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))

class Config:
    SECRET_KEY = "codepilot-development-secret"

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

    DATABASE_PATH = os.path.join(BASE_DIR, "codepilot.db")

    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
