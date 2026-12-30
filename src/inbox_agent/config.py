from datetime import timedelta, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
SAMPLE_EMAILS = DATA_DIR / "sample_emails.json"
SAMPLE_CALENDAR = DATA_DIR / "sample_calendar.json"
PROCESSED_LOG = DATA_DIR / "processed.json"
PENDING_ACTIONS = DATA_DIR / "pending.json"
MODEL = "qwen2.5:7b-instruct"
OLLAMA_URL = "http://localhost:11434"
MAX_STEPS = 20

LOCAL_TZ = timezone(timedelta(hours=4))