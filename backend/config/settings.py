from dotenv import load_dotenv
import os
from functools import lru_cache

# Load variables from .env file automatically
load_dotenv()

class Settings:
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-5")
        self.similarity_threshold = float(os.getenv("SIMILARITY_THRESHOLD", "0.80"))

        if not self.openai_api_key:
            # Do NOT crash the backend — allow fallback modes
            print("⚠️ WARNING: OPENAI_API_KEY not found. LLM features will use fallback mode.")


@lru_cache()
def get_settings():
    return Settings()
