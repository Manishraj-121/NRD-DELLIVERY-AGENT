ALLOWED = {
    "INITIATED": {"OUTBOUND_SENT"},
    "OUTBOUND_SENT": {"AWAITING_REPLY", "TIMED_OUT"},
    "AWAITING_REPLY": {"CLARIFYING", "RESOLVED", "HANDOFF_TO_HUMAN", "TIMED_OUT"},
    "CLARIFYING": {"CLARIFYING", "RESOLVED", "HANDOFF_TO_HUMAN", "TIMED_OUT"},
    "RESOLVED": {"CLOSED"},
    "CLOSED": set(),
    "TIMED_OUT": set(),
    "HANDOFF_TO_HUMAN": {"CLOSED"},
}

def can_transition(current: str, target: str) -> bool:
    return target in ALLOWED.get(current, set())