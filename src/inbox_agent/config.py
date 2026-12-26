from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
SAMPLE_EMAILS = DATA_DIR / "sample_emails.json"
PROCESSED_LOG = DATA_DIR / "processed.json"