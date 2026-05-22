# language_detect.py

PATTERNS = {
    "hi": ["haan", "nahi", "kya", "aap", "main", "hai", "bol", "mera", "baat", "ji", "theek", "accha", "shukriya", "namaste"],
    "ta": ["aamaa", "illai", "naan", "enna", "sollu", "vanakkam", "romba", "paarkalaam", "sari", "illaye"],
    "te": ["avunu", "kaadu", "nenu", "meeru", "cheppandi", "namaskaram", "bagundi", "leru", "ayina"],
}

def detect_language(text: str) -> str:
    text_lower = text.lower()
    scores = {lang: sum(1 for kw in kws if kw in text_lower) for lang, kws in PATTERNS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] >= 1 else "en"

def get_deepgram_lang_code(lang: str) -> str:
    return {"en": "en-IN", "hi": "hi", "ta": "ta", "te": "te"}.get(lang, "en-IN")

def get_greeting(lang: str, lead: dict) -> str:
    from prompts import GREETING_EN, GREETING_HI, GREETING_TA, GREETING_TE
    templates = {"en": GREETING_EN, "hi": GREETING_HI, "ta": GREETING_TA, "te": GREETING_TE}
    return templates.get(lang, GREETING_EN).format(
        lead_name=lead.get("name", ""),
        company_name=lead.get("company_name", "our company"),
        property_interest=lead.get("interest", "your property of interest"),
    )