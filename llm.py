# llm.py
import anthropic, json, re, os
from dotenv import load_dotenv
from prompts import SYSTEM_PROMPT
load_dotenv()

_client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def get_call_summary(history: list, lead: dict) -> dict:
    system = SYSTEM_PROMPT.format(
        company_name=lead.get("company_name", ""),
        lead_name=lead.get("name", ""),
        property_interest=lead.get("interest", ""),
        language="English",
    ) + "\nCall ended. Output ONLY valid JSON with keys: lead_name, language_used, interest_score (1-10), budget, preferred_location, bhk, timeline, interior_interest (bool), outcome, follow_up_date, notes."

    msgs = history + [{"role": "user", "content": "Call ended. Give summary JSON."}]
    resp = _client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=500,
        system=system,
        messages=msgs,
    )
    raw = resp.content[0].text.strip()
    try:
        return json.loads(raw)
    except Exception:
        m = re.search(r'\{.*\}', raw, re.DOTALL)
        return json.loads(m.group()) if m else {"error": "parse failed"}