"""Central environment and path configuration for Citizen Rights Guide.

Loads variables from the repository's `.env` file using python-dotenv without
requiring secrets to be populated at import time.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR: Path = Path(__file__).resolve().parent.parent
ENV_PATH: Path = BASE_DIR / ".env"
DATA_DIR: Path = BASE_DIR / "data"
DATA_RAW_DIR: Path = DATA_DIR / "raw"
DATA_PROCESSED_DIR: Path = DATA_DIR / "processed"

DEFAULT_MONGODB_DATABASE: str = "citizen_rights_guide"

# Load `.env` from the repository root regardless of the caller's working directory.
load_dotenv(dotenv_path=ENV_PATH)


def _get_env(name: str, default: str = "") -> str:
    """Return a stripped environment variable value or a fallback default."""
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip()


GEMINI_API_KEY: str = _get_env("GEMINI_API_KEY")
VOYAGE_API_KEY: str = _get_env("VOYAGE_API_KEY")
MONGODB_URI: str = _get_env("MONGODB_URI")
MONGODB_DATABASE: str = _get_env("MONGODB_DATABASE") or DEFAULT_MONGODB_DATABASE


def get_required_env(name: str) -> str:
    """Return a required environment variable or raise a clear ValueError.

    Args:
        name: Environment variable name to read.

    Raises:
        ValueError: If the variable is unset or blank.
    """
    value = _get_env(name)
    if not value:
        raise ValueError(
            f"Missing required environment variable '{name}'. "
            f"Please set '{name}' in '{ENV_PATH}' (see '.env.example')."
        )
    return value


def validate_mongodb_config() -> tuple[str, str]:
    """Validate and return `(mongodb_uri, mongodb_database)` for PyMongo."""
    uri = get_required_env("MONGODB_URI")
    database = _get_env("MONGODB_DATABASE") or DEFAULT_MONGODB_DATABASE
    return uri, database


def validate_api_keys() -> dict[str, str]:
    """Validate and return required external LLM and embedding API keys."""
    return {
        "GEMINI_API_KEY": get_required_env("GEMINI_API_KEY"),
        "VOYAGE_API_KEY": get_required_env("VOYAGE_API_KEY"),
    }
