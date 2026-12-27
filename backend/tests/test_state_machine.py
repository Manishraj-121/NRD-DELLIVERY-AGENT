from app.state_machine import can_transition

def test_illegal_transition():
    assert can_transition("INITIATED", "OUTBOUND_SENT")
    assert not can_transition("INITIATED", "RESOLVED")