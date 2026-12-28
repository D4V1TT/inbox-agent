import json
from argparse import Action
from datetime import date
from pathlib import Path

from inbox_agent.models import Email, Event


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


class SampleCalendar:
    """Reads events from a JSON file. Google Calendar can replace later."""

    def __init__(self, path: Path):
        raw = json.loads(path.read_text(encoding="utf-8"))
        self._events = [Event(**item) for item in raw]

    def events_on(self, day: date) -> list[Event]:
        events = [e for e in self._events if e.start.date() == day]
        return sorted(events, key=lambda e: e.start)


class PendingActions:
    """Drafts and events that wait for user's approval."""

    def __init__(self, path: Path):
        self._path = path

    def list_actions(self) -> list[dict]:
        if not self._path.exists():
            return []
        return json.loads(self._path.read_text(encoding="utf-8"))

    def add(self, action: dict) -> None:
        actions = self.list_actions()
        if action in actions:
            return
        actions.append(action)
        self._path.write_text(
            json.dumps(actions, indent=2, ensure_ascii=False), encoding="utf-8"
        )
