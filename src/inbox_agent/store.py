import json
from pathlib import Path

from inbox_agent.models import Email


class SampleInbox:
    """Reads emails from a JSON file."""

    def __init__(self, path: Path):
        raw = json.loads(path.read_text(encoding="utf-8"))
        self._emails = {item["id"]: Email(**item) for item in raw}

    def list_emails(self) -> list[Email]:
        return sorted(
            self._emails.values(), key=lambda e: e.received_at, reverse=True
        )

    def get(self, email_id: str) -> Email | None:
        return self._emails.get(email_id)


class ProcessedLog:
    """Remembers which emails the agent has already handled."""

    def __init__(self, path: Path):
        self._path = path
        self._ids: set[str] = set()
        if path.exists():
            self._ids = set(json.loads(path.read_text(encoding="utf-8")))

    def is_new(self, email_id: str) -> bool:
        return email_id not in self._ids

    def mark_new(self, email_id: str) -> None:
        self._ids.add(email_id)
        self._path.write_text(json.dumps(sorted(self._ids)), encoding="utf-8")