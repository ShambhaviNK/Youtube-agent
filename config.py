"""Configuration for YouTube Growth Analyzer."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")
MAX_VIDEOS_TO_FETCH = int(os.getenv("MAX_VIDEOS_TO_FETCH", "50"))
TRENDS_TIMEFRAME = os.getenv("TRENDS_TIMEFRAME", "today 12-m")  # pytrends: "today 12-m", "today 3-m", etc.
