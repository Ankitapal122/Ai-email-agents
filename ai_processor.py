import os
import json
import anthropic

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are an email triage assistant. Given an email, respond ONLY
with a valid JSON object (no markdown, no preamble) with these exact keys:

{
  "category": one of ["Work", "Personal", "Sales/Lead", "Support", "Spam", "Newsletter", "Other"],
  "priority": one of ["High", "Medium", "Low"],
  "reply": "a short, polite, professional draft reply to this email (2-4 sentences)",
  "auto_reply": true or false
}
"""


def analyze_email(sender: str, subject: str, body: str) -> dict:
    user_message = f"From: {sender}\nSubject: {subject}\n\nBody:\n{body}"

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    raw_text = response.content[0].text.strip()

    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        raw_text = raw_text.replace("json\n", "", 1)

    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError:
        parsed = {
            "category": "Other",
            "priority": "Medium",
            "reply": "",
            "auto_reply": False,
        }

    return parsed