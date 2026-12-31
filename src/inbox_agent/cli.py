from inbox_agent.agent import triage, create_llm
from inbox_agent.config import PROCESSED_LOG, SAMPLE_EMAILS, SAMPLE_CALENDAR, PENDING_ACTIONS
from inbox_agent.store import ProcessedLog, SampleInbox, SampleCalendar, PendingActions
from inbox_agent.tools import Toolbox


def main() -> None:
    inbox = SampleInbox(SAMPLE_EMAILS)
    log = ProcessedLog(PROCESSED_LOG)
    calendar = SampleCalendar(SAMPLE_CALENDAR)
    pending_actions = PendingActions(PENDING_ACTIONS)
    llm = create_llm()
    toolbox = Toolbox(inbox, calendar, pending_actions)

    new = [e for e in inbox.list_emails() if log.is_new(e.id)]
    print(f"{len(new)} new emails\n")
    for e in new:
        status = "unread" if e.unread else "read"
        print(f"[{e.id}] {e.received_at:%d %b %H:%M} | {status} | {e.sender}")
        print(f"     {e.subject}")
        triage_result = triage(e, llm, toolbox)
        if hasattr(triage_result, "category"):
            print(triage_result.category)
            print(triage_result.summary)
            print(triage_result.deadline)
        else:
            print(triage_result)


if __name__ == "__main__":
    main()