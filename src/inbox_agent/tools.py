import json
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from inbox_agent.config import LOCAL_TZ
from inbox_agent.store import PendingActions, SampleCalendar, SampleInbox


class Args(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ReadEmailArgs(Args):
    email_id: str = Field(description="Email ID, for example m1")


class SearchEmailsArgs(Args):
    query: str = Field(
        min_length=1, description="Words to find in the sender, subject or body"
    )


class CheckCalendarArgs(Args):
    day: date = Field(description="Day to check, as YYYY-MM-DD")


class ProposeEventArgs(Args):
    email_id: str = Field(description="ID of the email that mentions the event")
    title: str = Field(min_length=1)
    start: datetime = Field(description="Start time, as YYYY-MM-DDTHH:MM")
    duration_minutes: int = Field(default=60, gt=0, le=1440)


class SaveDraftArgs(Args):
    email_id: str = Field(description="ID of the email to reply to")
    body: str = Field(min_length=1, description="Text of the reply")


class Toolbox:
    """The only actions the agent can take. None of them sends anything."""
    def __init__(
        self, inbox: SampleInbox, calendar: SampleCalendar, pending: PendingActions
    ):
        self._inbox = inbox
        self._calendar = calendar
        self._pending = pending
        # name -> (function, arguments, description for the model)
        self._tools = {
            "read_email": (
                self._read_email, ReadEmailArgs,
                "Read the full text of one email.",
            ),
            "search_emails": (
                self._search_emails, SearchEmailsArgs,
                "Find emails that contain all the given words.",
            ),
            "check_calendar": (
                self._check_calendar, CheckCalendarArgs,
                "List the user's events on one day",
            ),
            "propose_event": (
                self._propose_event, ProposeEventArgs,
                "Suggest a calendar event. The user must approve it.",
            ),
            "save_draft": (
                self._save_draft, SaveDraftArgs,
                "Save a reply to an email's sender. The user must approve it.",
            ),
        }

    def schemas(self) -> list[dict]:
        """Tool description in the format chat models expect."""
        return [
            {
                "type": "function",
                "function": {
                    "name": name,
                    "description": description,
                    "parameters": args_model.model_json_schema(),
                },
            }
            for name, (_, args_model, description) in self._tools.items()
        ]

    def run(self, name: str, arguments: dict) -> str:
        """Run one tool. Errors go back as text so the model can correct itself."""
        if name not in self._tools:
            return _error(f"Unknown tool '{name}'. Use: {', '.join(self._tools)}")
        function, args_model, _ = self._tools[name]
        try:
            result = function(args_model(**arguments))
        except ValidationError as exc:
            problems = [
                f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()
            ]
            return _error("; ".join(problems))
        except LookupError as exc:
            return _error(exc.args[0])
        return json.dumps(result, ensure_ascii=False)

    def _get_email(self, email_id: str):
        email = self._inbox.get(email_id)
        if email is None:
            raise LookupError(f"No email with ID '{email_id}'")
        return email

    def _read_email(self, args: ReadEmailArgs) -> dict:
        return self._get_email(args.email_id).model_dump(mode="json")

    def _search_emails(self, args: SearchEmailsArgs) -> list[dict]:
        words = args.query.lower().split()
        found = []
        for e in self._inbox.list_emails():
            text = f"{e.sender} {e.subject} {e.body}".lower()
            if all(word in text for word in words):
                found.append(
                    {
                        "id": e.id,
                        "sender": e.sender,
                        "subject": e.subject,
                        "received_at": e.received_at.isoformat(),
                    }
                )
        return found[:10]

    def _check_calendar(self, args: CheckCalendarArgs) -> list[dict]:
        return [
            {"title": e.title, "start": f"{e.start:%H:%M}", "end": f"{e.end:%H:%M}"}
            for e in self._calendar.events_on(args.day)
        ]

    def _propose_event(self, args: ProposeEventArgs) -> dict:
        self._get_email(args.email_id)
        start = args.start
        if start.tzinfo is None:
            start = start.replace(tzinfo=LOCAL_TZ)
        self._pending.add(
            {
                "type": "event",
                "email_id": args.email_id,
                "title": args.title,
                "start": start.isoformat(),
                "duration_minutes": args.duration_minutes,
            }
        )
        return {"status": "waiting for approval"}

    def _save_draft(self, args: SaveDraftArgs) -> dict:
        email = self._get_email(args.email_id)
        self._pending.add(
            {
                "type": "draft",
                "email_id": email.id,
                "to": email.sender,
                "subject": f"Re: {email.subject}",
                "body": args.body,
            }
        )
        return {"status": "waiting for approval"}


def _error(message: str) -> str:
    return json.dumps({"error": message}, ensure_ascii=False)