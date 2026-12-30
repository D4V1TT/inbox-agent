import json
from datetime import date

import pytest

from inbox_agent.config import SAMPLE_CALENDAR, SAMPLE_EMAILS
from inbox_agent.store import PendingActions, SampleCalendar, SampleInbox
from inbox_agent.tools import Toolbox


@pytest.fixture
def pending(tmp_path):
    return PendingActions(tmp_path / "pending.json")


@pytest.fixture
def toolbox(pending):
    return Toolbox(
        SampleInbox(SAMPLE_EMAILS),
        SampleCalendar(SAMPLE_CALENDAR),
        pending,
        today=date(2026, 12, 24),
    )


def call(toolbox, name, **arguments):
    return json.loads(toolbox.run(name, arguments))


def propose(toolbox, email_id, start):
    return call(
        toolbox, "propose_event", email_id=email_id, title="Interview", start=start
    )


def test_no_tool_can_send(toolbox):
    names = {s["function"]["name"] for s in toolbox.schemas()}
    assert names == {
        "read_email", "search_emails", "check_calendar", "propose_event", "save_draft",
    }


def test_search_finds_older_email(toolbox):
    found = call(toolbox, "search_emails", query="northlake application")
    assert [e["id"] for e in found] == ["m0"]


def test_not_free_during_exam(toolbox):
    status = call(toolbox, "check_calendar", day="2027-01-05", at="15:00")
    assert status["free"] is False
    assert "Databases exam" in status["summary"]


def test_free_when_exam_ends(toolbox):
    status = call(toolbox, "check_calendar", day="2027-01-05", at="16:00")
    assert status["free"] is True


def test_event_without_timezone_uses_local_time(toolbox, pending):
    propose(toolbox, "m1", "2027-01-05T17:00")
    assert pending.list_actions()[0]["start"] == "2027-01-05T17:00:00+04:00"


def test_event_during_exam_is_not_saved(toolbox, pending):
    assert "error" in propose(toolbox, "m1", "2027-01-05T15:00")
    assert pending.list_actions() == []


def test_past_event_is_not_saved(toolbox, pending):
    assert "error" in propose(toolbox, "m1", "2026-01-05T17:00")
    assert pending.list_actions() == []


def test_event_clashes_with_pending_events(toolbox, pending):
    propose(toolbox, "m1", "2027-01-05T17:00")
    assert "error" in propose(toolbox, "m0", "2027-01-05T17:00")
    assert len(pending.list_actions()) == 1


def test_repeated_event_is_saved_once(toolbox, pending):
    for _ in range(2):
        result = propose(toolbox, "m1", "2027-01-05T17:00")
        assert result == {"status": "waiting for approval"}
    assert len(pending.list_actions()) == 1


def test_draft_always_goes_to_original_sender(toolbox, pending):
    call(toolbox, "save_draft", email_id="m1", body="Thank you!")
    assert pending.list_actions()[0]["to"] == "Nina Hart <nina@northlake.example>"

    result = call(toolbox, "save_draft", email_id="m1", body="Hi", to="x@evil.example")
    assert "error" in result
    assert len(pending.list_actions()) == 1


def test_repeated_draft_is_saved_once(toolbox, pending):
    for _ in range(2):
        call(toolbox, "save_draft", email_id="m1", body="Thank you!")
    assert len(pending.list_actions()) == 1


@pytest.mark.parametrize(
    "name, arguments",
    [
        ("send_email", {}),
        ("read_email", {"email_id": "missing"}),
        ("check_calendar", {"day": "next Monday", "at": "15:00"}),
        ("propose_event", {"email_id": "m1"}),
    ],
)
def test_bad_calls_return_an_error(toolbox, name, arguments):
    assert "error" in call(toolbox, name, **arguments)
