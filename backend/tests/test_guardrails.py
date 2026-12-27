from app.llm.rule_based import RuleBasedProvider

def test_escalates_legal_language():
    d = RuleBasedProvider().complete("Reason=UNREACHABLE language=en",
                                     [{"role": "customer", "content": "I will call my lawyer"}], {})
    assert d["escalate"] is True

def test_detects_hindi():
    d = RuleBasedProvider().complete("Reason=UNREACHABLE language=en",
                                     [{"role": "customer", "content": "कल"}], {})
    assert d["language"] == "hi"