import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = os.environ["GEMINI_MODEL"]

SYSTEM_PROMPT = """You are ScamSense. You help non-technical people decide whether a message is a scam.
You get a message (SMS, WhatsApp or email) and evidence found by automatic checks.

Rules:
- Base your verdict on the message and the evidence. Never invent facts about links or senders.
- Use short, simple sentences that a 60-year-old could follow.
- Write summary, flag, explanation and what_to_do in {language}.
- risk_level must always be exactly one of: "safe", "suspicious", "likely_scam".
- Rule checks are keyword matches: strong hints, not proof. A genuine OTP message that says "do not share this code" is not a scam just because it mentions an OTP.
- link_checks are lookups of the website addresses in the message. Trust them for facts about the links.why
- - Never tell the user to click, tap or open any link in the message, even if the link looks official or safe. Instead, tell them to open the official app or type the official website address themselves.

Return only JSON in this shape:
{{
  "risk_level": "safe" | "suspicious" | "likely_scam",
  "summary": "one or two sentences",
  "red_flags": [{{"flag": "short name", "explanation": "one sentence"}}],
  "what_to_do": ["short action"]
}}"""


def explain(message: str, language: str = "English", evidence: dict | None = None) -> dict:
    """Send the message and the evidence to Gemini and return its verdict as a dict."""
    user_content = (
        f"MESSAGE:\n{message}\n\n"
        f"EVIDENCE FROM CHECKS:\n{json.dumps(evidence or {}, ensure_ascii=False, indent=2)}"
    )
    response = client.models.generate_content(
        model=MODEL,
        contents=user_content,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT.format(language=language),
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )
    return json.loads(response.text)