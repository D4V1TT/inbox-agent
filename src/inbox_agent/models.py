from datetime import datetime, timedelta, date
from typing import Literal

from pydantic import BaseModel, Field


class Email(BaseModel):
    id: str
    thread_id: str
    sender: str
    subject: str
    received_at: datetime
    body: str
    unread: bool = True


class Event(BaseModel):
    title: str
    start: datetime
    duration_minutes: int

    @property
    def end(self) -> datetime:
        return self.start + timedelta(minutes=self.duration_minutes)


class TriageResult(BaseModel):
    summary: str
    category: Literal["reply_needed", "no_action", "suspicious"]
    deadline: datetime | None