"""Configuration settings loaded from environment variables."""

import os
from typing import Final

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Azure Document Intelligence Configuration
AZURE_OCR_ENDPOINT: Final[str] = os.getenv("AZURE_OCR_ENDPOINT", "").strip()
AZURE_OCR_KEY: Final[str] = os.getenv("AZURE_OCR_KEY", "").strip()
AZURE_OCR_MODEL: Final[str] = os.getenv("AZURE_OCR_MODEL", "prebuilt-receipt").strip()

# Validate required settings (fail-fast)
if not AZURE_OCR_ENDPOINT:
    raise ValueError(
        "Missing required environment variable: AZURE_OCR_ENDPOINT\n"
        "Please set AZURE_OCR_ENDPOINT in your .env file.\n"
        "See .env.example for configuration template."
    )

if not AZURE_OCR_KEY:
    raise ValueError(
        "Missing required environment variable: AZURE_OCR_KEY\n"
        "Please set AZURE_OCR_KEY in your .env file.\n"
        "See .env.example for configuration template."
    )

# File processing configuration
MAX_FILE_SIZE_MB: Final[int] = 25  # Warn threshold for large files


# Singleton settings object
class Settings:
    """Settings accessor."""

    endpoint: str = AZURE_OCR_ENDPOINT
    api_key: str = AZURE_OCR_KEY
    default_model: str = AZURE_OCR_MODEL
    max_file_size_mb: int = MAX_FILE_SIZE_MB


settings = Settings()
