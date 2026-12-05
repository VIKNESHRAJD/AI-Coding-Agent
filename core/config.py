
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


class Config:

    AGENT_NAME = os.getenv(
        "AGENT_NAME", "AI Coding Agent"
    )

    VERSION = os.getenv(
        "AGENT_VERSION", "0.2.0"
    )

    MODEL = os.getenv(
        "OLLAMA_MODEL", "qwen2.5-coder:3b"
    )

    OLLAMA_URL = os.getenv(
        "OLLAMA_URL", "http://localhost:11434"
    )

    TEMPERATURE = float(
        os.getenv("LLM_TEMPERATURE", "0.1")
    )

    TIMEOUT = int(
        os.getenv("LLM_TIMEOUT", "300")
    )

    MAX_RETRIES = int(
        os.getenv("MAX_RETRIES", "3")
    )

    CONTEXT_SIZE = int(
        os.getenv("CONTEXT_SIZE", "4096")
    )

    MAX_HISTORY = int(
        os.getenv("MAX_HISTORY", "4")
    )

    BASE_DIR = BASE_DIR
    WORKSPACE = BASE_DIR / "workspace"
    LOG_DIR = BASE_DIR / "logs"

    @classmethod
    def initialize(cls):

        cls.WORKSPACE.mkdir(
            parents=True, exist_ok=True
        )

        cls.LOG_DIR.mkdir(
            parents=True, exist_ok=True
        )


Config.initialize()
