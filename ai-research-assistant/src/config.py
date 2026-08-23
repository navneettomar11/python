"""Application Configuration."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Project Paths
ROOT_DIR = Path(__file__).parent.parent
SRC_DIR = ROOT_DIR / "src"

# API keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Model Settings
DEFAULT_MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4")
MAX_SERP_RESULTS = int(os.getenv("MAX_SERP_RESULTS", "10"))
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "8"))
DEFAULT_TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
