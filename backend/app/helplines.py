"""Official helplines shown in the app. Checked against public sources in December 2026;
re-check numbers and hours before each release."""

CRISIS_LINES = [
    {
        "name": "Tele-MANAS (Government of India)",
        "phone": "14416",
        "alt_phone": "1-800-891-4416",
        "hours": "24/7, free, many Indian languages",
        "url": "https://telemanas.mohfw.gov.in/",
    },
    {
        "name": "Vandrevala Foundation",
        "phone": "+91 99996 66555",
        "alt_phone": None,
        "hours": "24/7, call or WhatsApp",
        "url": "https://www.vandrevalafoundation.com/",
    },
    {
        "name": "1Life Crisis Support",
        "phone": "+91 78930 78930",
        "alt_phone": None,
        "hours": "24/7, suicide prevention and crisis support",
        "url": "https://1life.org.in/",
    },
]

EMERGENCY = {"name": "Emergency services (India)", "phone": "112"}

INTERNATIONAL = {
    "name": "Find A Helpline (outside India)",
    "url": "https://findahelpline.com/",
}


def all_helplines() -> dict:
    return {"crisis_lines": CRISIS_LINES, "emergency": EMERGENCY, "international": INTERNATIONAL}
