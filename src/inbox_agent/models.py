from datetime import datetime, timedelta

from pydantic import BaseModel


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