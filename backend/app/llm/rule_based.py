from .base import LLMProvider

LANG_KEYWORDS = {
    "hi": ["नमस्ते", "हाँ", "कल", "आज", "पता", "रद्द", "हैलो", "क्यों", "कहाँ"],
    "ta": ["வணக்கம்", "ஆம்", "இன்று", "நாளை", "முகவரி", "ரத்து", "விசாரணை"],
    "te": ["నమస్తే", "అవును", "ఈరోజు", "రేపు", "చిరునామా", "రద్దు", "దర్యాప్తు"],
    "bn": ["নমস্কার", "হ্যাঁ", "আজ", "কাল", "ঠিকানা", "বাতিল", "তদন্ত"],
    "mr": ["नमस्कार", "होय", "आज", "उद्या", "पत्ता", "रद्द", "चौकशी"],
}


class RuleBasedProvider(LLMProvider):
    def complete(self, system: str, messages: list[dict], schema: dict) -> dict:
        last = (messages[-1]["content"] if messages else "").strip().lower()
        reason = self._extract_reason(system)
        lang = self._detect_lang(last) or self._extract_lang(system)

        slot_updates = {}
        intent = "clarify"
        escalate = False

        # 1. Questions (why / where / kaha / कहाँ)
        if any(w in last for w in ["where is my", "where my", "why", "kaha", "कहाँ", "क्यों", "எங்கே", "ఎక్కడ", "কোথায়", "कुठे"]):
            intent = "question"
            reply = self._answer_question(reason)

        # 2. Investigate (check BEFORE cancel)
        elif any(w in last for w in ["investigate", "fraud", "जाँच", "விசாரணை", "దర్యాప్తు", "তদন্ত", "चौकशी"]):
            intent = "investigate"
            slot_updates["not_ordered_action"] = "investigate"
            reply = "Okay, I've flagged this order for investigation. Our team will check with the brand."

        # 3. Cancel
        elif any(w in last for w in ["cancel", "रद्द", "ரத்து", "రద్దు", "বাতিল", "रद्द करा"]):
            intent = "cancel"
            slot_updates["not_ordered_action"] = "cancel"
            slot_updates["cod_confirm"] = True
            reply = "Got it — I've cancelled this delivery and updated your order."

        # 4. Redelivery today / tomorrow
        elif any(w in last for w in ["today", "आज", "இன்று", "ఈరోజు", "আজ"]):
            intent = "slot"
            slot_updates["slot_time"] = "today 18:00-20:00"
            slot_updates["cod_confirm"] = True
            reply = "Confirmed: redelivery today between 6–8 PM."

        elif any(w in last for w in ["tomorrow", "कल", "நாளை", "రేపు", "কাল", "उद्या"]):
            intent = "slot"
            slot_updates["slot_time"] = "tomorrow 10:00-12:00"
            slot_updates["cod_confirm"] = True
            reply = "Confirmed: redelivery tomorrow between 10 AM–12 PM."

        # 5. Keep current address (explicit confirm button / phrase)
        elif any(w in last for w in ["keep current address", "address is correct", "address correct", "same address", "address ok"]):
            intent = "confirm"
            slot_updates["address"] = {"line1": "Existing address confirmed"}
            slot_updates["pin"] = "560001"
            slot_updates["cod_confirm"] = True
            reply = "Got it — we'll attempt redelivery to your current address. Would you like it today or tomorrow?"

        # 6. Enter new address (prompt to type address; don't resolve yet)
        elif any(w in last for w in ["enter new address", "correct address", "change address", "update address", "new address", "address change"]):
            intent = "address"
            reply = "Please type your full corrected address with PIN code."

        # 7. User typed an actual address (contains digits or is a longer text with address words)
        elif (
            any(w in last for w in ["address", "पता", "முகவரி", "చిరునామా", "ঠিকানা", "पत्ता"])
            or (any(ch.isdigit() for ch in last) and len(last) > 10)
        ):
            intent = "address"
            slot_updates["address"] = {"line1": last}
            slot_updates["pin"] = "560001"
            slot_updates["cod_confirm"] = True
            reply = "Address captured and PIN verified. Redelivery scheduled."

        # 8. Greetings / general queries (keep session open)
        elif any(w in last for w in ["hi", "hello", "hey", "hii", "namaste", "नमस्ते", "order", "delivery", "product", "iphone", "what", "kya"]):
            intent = "greeting"
            reply = self._prompt_for_reason(reason)

        # 9. Escalation
        elif any(w in last for w in ["refund", "lawyer", "complaint", "police", "consumer"]):
            intent = "escalate"
            escalate = True
            reply = "Connecting you to a human support agent."

        # 10. Fallback
        else:
            intent = "clarify"
            reply = self._prompt_for_reason(reason)

        return {
            "intent": intent,
            "language": lang,
            "slot_updates": slot_updates,
            "escalate": escalate,
            "reply_text": reply,
        }

    def _answer_question(self, reason: str) -> str:
        if reason == "UNREACHABLE":
            return "Your delivery attempt failed because we couldn't reach you. Would you like redelivery today or tomorrow?"
        if reason == "WRONG_ADDRESS":
            return "The delivery address on file was incomplete. Is your current address correct, or would you like to enter a new address?"
        if reason == "NOT_ORDERED":
            return "This order is on hold because it was reported as not placed by you. Do you want to cancel it or have us investigate?"
        return "Let me help you with your delivery. Would you like to reschedule or cancel?"

    def _prompt_for_reason(self, reason: str) -> str:
        if reason == "UNREACHABLE":
            return "Hi! When should we redeliver your order? Reply 'today' or 'tomorrow'."
        if reason == "WRONG_ADDRESS":
            return "Hi! Is your current address correct, or would you like to enter a new address?"
        if reason == "NOT_ORDERED":
            return "Hi! You reported this order wasn't placed by you. Reply 'cancel' or 'investigate'."
        return "Please reply so we can resolve your delivery."

    def _detect_lang(self, text: str):
        for lang, words in LANG_KEYWORDS.items():
            if any(w in text for w in words):
                return lang
        return None

    def _extract_reason(self, system: str) -> str:
        for r in ["UNREACHABLE", "WRONG_ADDRESS", "NOT_ORDERED", "REFUSED"]:
            if r in system:
                return r
        return "UNREACHABLE"

    def _extract_lang(self, system: str) -> str:
        for l in ["hi", "en", "ta", "te", "bn", "mr"]:
            if f"language={l}" in system:
                return l
        return "en"