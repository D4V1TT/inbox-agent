from inbox_agent.config import PROCESSED_LOG, SAMPLE_EMAILS
from inbox_agent.store import ProcessedLog, SampleInbox


def main() -> None:
    inbox = SampleInbox(SAMPLE_EMAILS)
    log = ProcessedLog(PROCESSED_LOG)

    new = [e for e in inbox.list_emails() if log.is_new(e.id)]
    print(f"{len(new)} new emails\n")
    for e in new:
        status = "unread" if e.unread else "read"
        print(f"[{e.id}] {e.received_at:%d %b %H:%M} | {status} | {e.sender}")
        print(f"     {e.subject}")


if __name__ == "__main__":
    main()