REQUIRED_SLOTS = {
    "UNREACHABLE": ["slot_time", "cod_confirm"],
    "WRONG_ADDRESS": ["address", "pin", "cod_confirm"],
    "NOT_ORDERED": ["not_ordered_action"],
    "REFUSED": [],
}

def slots_complete(reason: str, slots: dict) -> bool:
    for k in REQUIRED_SLOTS.get(reason, []):
        v = slots.get(k)
        if v in (None, "", False):
            return False
    # For WRONG_ADDRESS, don't resolve unless an actual address string > 5 chars was captured
    if reason == "WRONG_ADDRESS":
        addr = slots.get("address") or {}
        if not isinstance(addr, dict) or len(str(addr.get("line1", "")).strip()) < 5:
            return False
    return True

def resolution_for(reason: str, slots: dict) -> str:
    if reason == "UNREACHABLE":
        return "REDELIVER"
    if reason == "WRONG_ADDRESS":
        return "ADDRESS_FIX"
    if reason == "NOT_ORDERED":
        return "CANCEL" if slots.get("not_ordered_action") == "cancel" else "UNRESOLVED"
    return "UNRESOLVED"