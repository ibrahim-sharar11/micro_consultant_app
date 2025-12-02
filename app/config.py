import os
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()

class Settings:
    def __init__(self):
        # Ollama settings (local, free)
        self.OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")
        # Legacy OpenAI settings (not used, kept for compatibility)
        self.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
        self.OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
        # Common settings
        self.INDEX_PATH = os.getenv("INDEX_PATH", "data/index.json")
        self.DATA_DIR = os.getenv("DATA_DIR", "data/sample_docs")
        self.MAX_INPUT_CHARS = int(os.getenv("MAX_INPUT_CHARS", "2000"))
        self.LOG_PATH = os.getenv("LOG_PATH", "logs/requests.log")

settings = Settings()

