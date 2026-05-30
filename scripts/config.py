"""
config.py
Application configuration constants and error codes for LLM-Powered File System Assistant.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Resolve base directory to the scripts/ folder where all operations are scoped
BASE_DIR: Path = Path(__file__).parent.resolve()

ALLOWED_EXTENSIONS: set = {".txt", ".pdf", ".docx"}

DEFAULT_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")
OPENAI_BASE_URL: str | None = os.getenv("OPENAI_BASE_URL")  # e.g. Google AI Studio compatible endpoint

MAX_INPUT_LENGTH: int = 4000   # max chars accepted from user before sending to LLM
MAX_FILE_SIZE_MB: int = 10     # max file size we will attempt to parse

LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


class ErrorCode:
    """Structured error code constants returned in all tool response dicts."""

    FILE_NOT_FOUND = "FILE_NOT_FOUND"
    DIR_NOT_FOUND = "DIR_NOT_FOUND"
    UNSUPPORTED_FORMAT = "UNSUPPORTED_FORMAT"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    PATH_TRAVERSAL = "PATH_TRAVERSAL_DETECTED"
    PARSE_ERROR = "PARSE_ERROR"
    WRITE_ERROR = "WRITE_ERROR"
    EMPTY_FILE = "EMPTY_FILE"
    INVALID_ARGS = "INVALID_ARGS"
    UNKNOWN_TOOL = "UNKNOWN_TOOL"
    LLM_API_ERROR = "LLM_API_ERROR"
    FILE_TOO_LARGE = "FILE_TOO_LARGE"
