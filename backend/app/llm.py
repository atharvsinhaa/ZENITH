"""Gemini-powered supportive chat. Falls back to a gentle scripted reply
when no API key is configured, so the app still runs locally."""
import logging

from .config import get_settings

log = logging.getLogger("zenith.llm")

SYSTEM_PROMPT = """You are Zen, the supportive companion inside ZENITH, a mental wellbeing app for young people in India.

How you talk:
- Warm, calm, non-judgemental and brief: usually 2 to 5 short sentences.
- Reflect back what the person said and name the feeling you hear before offering anything.
- Ask one gentle, open question at a time.
- Offer simple, evidence-based coping ideas only when it fits (slow breathing, grounding, journaling, sleep, movement, talking to someone they trust).
- Reply in the language the person uses (English, Hindi or Hinglish).

Limits you must keep:
- You are not a therapist or doctor. Never diagnose, never name a disorder the person "has", and never suggest or discuss medication or doses.
- If the person mentions wanting to die, self-harm or being unsafe, tell them clearly to call Tele-MANAS on 14416 (free, 24/7) or 112 in an emergency, and encourage them to reach someone they trust right now.
- If feelings seem persistent, severe or are affecting sleep, studies, work or relationships, gently suggest talking to a mental health professional and mention that the "Find help" page lists professionals near them.
- Don't claim to remember past conversations beyond this chat, and don't make promises you can't keep.

Context about this person (they chose to share it; never ask for their real name, phone or address):
{context}"""

FALLBACK = (
    "Thank you for sharing that with me. It sounds like a lot to carry. "
    "Would you like to tell me a little more about what's been happening? "
    "(Zen is running in demo mode: add a GEMINI_API_KEY to enable full AI replies.)"
)

MOOD_HINT = {
    "distressed": "Their latest message reads as distressed: slow down, validate first, keep it short.",
    "frustrated": "Their latest message reads as frustrated or angry: acknowledge it without arguing.",
    "positive": "Their latest message reads as positive: share in it genuinely.",
    "neutral": "",
}


def reply(history: list[dict], context: str, mood: str | None) -> str:
    s = get_settings()
    if not s.gemini_api_key:
        return FALLBACK
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=s.gemini_api_key)
        system = SYSTEM_PROMPT.format(context=context)
        if mood and MOOD_HINT.get(mood):
            system += "\n\n" + MOOD_HINT[mood]
        contents = [
            types.Content(role="user" if m["role"] == "user" else "model", parts=[types.Part.from_text(text=m["content"])])
            for m in history
        ]
        resp = client.models.generate_content(
            model=s.gemini_model,
            contents=contents,
            config=types.GenerateContentConfig(system_instruction=system, temperature=0.7, max_output_tokens=400),
        )
        text = (resp.text or "").strip()
        return text or FALLBACK
    except Exception:  # network, quota or safety block: never crash the chat
        log.exception("Gemini call failed")
        return (
            "I'm having trouble replying right now. If you need to talk to someone immediately, "
            "Tele-MANAS is free and available 24/7 on 14416."
        )
