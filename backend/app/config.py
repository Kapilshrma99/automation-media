import os
from dotenv import load_dotenv

load_dotenv()

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./videos.db")

# Redis
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
YOUTUBE_CLIENT_ID = os.getenv("YOUTUBE_CLIENT_ID", "")
YOUTUBE_CLIENT_SECRET = os.getenv("YOUTUBE_CLIENT_SECRET", "")
LUMA_API_KEY = os.getenv("LUMA_API_KEY", "")

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# App settings
APP_NAME = "YouTube Shorts Generator"
DEBUG = os.getenv("DEBUG", "False") == "True"
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

# Video settings
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 24
VIDEO_DURATION_DEFAULTS = [15, 30, 45, 60]
VIDEO_PROVIDER = os.getenv("VIDEO_PROVIDER", "luma" if LUMA_API_KEY else "template").lower()
LUMA_MODEL = os.getenv("LUMA_MODEL", "ray-flash-2")
LUMA_RESOLUTION = os.getenv("LUMA_RESOLUTION", "720p")
LUMA_ASPECT_RATIO = os.getenv("LUMA_ASPECT_RATIO", "9:16")
LUMA_GENERATION_DURATION = os.getenv("LUMA_GENERATION_DURATION", "5s")
LUMA_POLL_INTERVAL_SECONDS = int(os.getenv("LUMA_POLL_INTERVAL_SECONDS", "8"))
LUMA_TIMEOUT_SECONDS = int(os.getenv("LUMA_TIMEOUT_SECONDS", "600"))

# File paths
GENERATED_DIR = os.path.join(os.path.dirname(__file__), "..", "generated")
os.makedirs(GENERATED_DIR, exist_ok=True)

# Celery
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL
