from inbox_agent.config import SAMPLE_EMAILS
from inbox_agent.store import ProcessedLog, SampleInbox


def test_newest_email_comes_first():
    emails = SampleInbox(SAMPLE_EMAILS).list_emails()
    assert [e.id for e in emails] == ["m3", "m2", "m1", "m0"]


def test_unknown_id_returns_none():
    assert SampleInbox(SAMPLE_EMAILS).get("missing") is None


def test_processed_loog_survives_restart(tmp_path):
    path = tmp_path / "processed.json"
    ProcessedLog(path).mark("m2")

    log = ProcessedLog(path)
    assert not log.is_new("m2")
    assert log.is_new("m1")