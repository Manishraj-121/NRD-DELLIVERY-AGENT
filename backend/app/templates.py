TEMPLATES = {
    "UNREACHABLE": {
        "en": "Hi {name}, your order #{order} (₹{cod} COD) couldn't be delivered today. Tap to reschedule → {link}",
        "hi": "नमस्ते {name}, आपका ऑर्डर #{order} (₹{cod} COD) आज डिलीवर नहीं हो सका। री-शेड्यूल करने के लिए टैप करें → {link}",
        "ta": "வணக்கம் {name}, ஆர்டர் #{order} (₹{cod} COD) இன்று டெலிவரி ஆகவில்லை. மறுதிட்டமிட → {link}",
        "te": "నమస్తే {name}, మీ ఆర్డర్ #{order} (₹{cod} COD) ఈరోజు డెలివరీ కాలేదు. రీషెడ్యూల్ → {link}",
        "bn": "নমস্কার {name}, আপনার অর্ডার #{order} (₹{cod} COD) আজ ডেলিভারি হয়নি। রিশিডিউল → {link}",
        "mr": "नमस्कार {name}, तुमचा ऑर्डर #{order} (₹{cod} COD) आज डिलीव्हर झाला नाही. पुन्हा शेड्यूल → {link}",
    },
    "WRONG_ADDRESS": {
        "en": "Hi {name}, the address for order #{order} looks incomplete. Confirm or correct it → {link}",
        "hi": "नमस्ते {name}, ऑर्डर #{order} का पता अधूरा लग रहा है। सही करें → {link}",
        "ta": "வணக்கம் {name}, ஆர்டர் #{order} முகவரி முழுமையாக இல்லை. சரிசெய்ய → {link}",
        "te": "నమస్తే {name}, ఆర్డర్ #{order} చిరునామా అసంపూర్ణంగా ఉంది. సరిచేయండి → {link}",
        "bn": "নমস্কার {name}, অর্ডার #{order}-এর ঠিকানা অসম্পূর্ণ। ঠিক করুন → {link}",
        "mr": "नमस्कार {name}, ऑर्डर #{order} चा पत्ता अपूर्ण आहे. दुरुस्त करा → {link}",
    },
    "NOT_ORDERED": {
        "en": "Hi {name}, you said order #{order} wasn't placed by you. Cancel or investigate? → {link}",
        "hi": "नमस्ते {name}, आपने कहा ऑर्डर #{order} आपने नहीं किया। रद्द करें या जाँच करें? → {link}",
        "ta": "வணக்கம் {name}, ஆர்டர் #{order} நீங்கள் செய்யவில்லை எனக் கூறினீர்கள். ரத்து அல்லது விசாரணை? → {link}",
        "te": "నమస్తే {name}, ఆర్డర్ #{order} మీరు చేయలేదని చెప్పారు. రద్దు లేదా దర్యాప్తు? → {link}",
        "bn": "নমস্কার {name}, অর্ডার #{order} আপনি করেননি বলেছেন। বাতিল নাকি তদন্ত? → {link}",
        "mr": "नमस्कार {name}, ऑर्डर #{order} तुम्ही केला नाही असे सांगितले. रद्द करायचे की चौकशी? → {link}",
    },
}

QUICK_REPLIES = {
    "UNREACHABLE": ["Redeliver today", "Redeliver tomorrow", "Pick a slot"],
    "WRONG_ADDRESS": ["Address is correct", "Correct address"],
    "NOT_ORDERED": ["Cancel order", "Investigate"],
    "REFUSED": [],
}

def render_template(reason: str, lang: str, ctx: dict) -> str:
    t = TEMPLATES.get(reason, TEMPLATES["UNREACHABLE"])
    return t.get(lang, t["en"]).format(**ctx)