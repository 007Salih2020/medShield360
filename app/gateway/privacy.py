import re

PATTERNS = [r"\b[A-Z]\d{9}\b", r"\bMRN[-:]?\d+\b", r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
            r"\b(?:sk-|Bearer\s+)[A-Za-z0-9_-]{8,}", r"\b\d{3}-\d{2}-\d{4}\b"]


def redact(text):
    count = 0
    for pattern in PATTERNS:
        text, matches = re.subn(pattern, "[REDACTED]", text, flags=re.I)
        count += matches
    return {"text": text, "matches": count, "coverage": "reduced detection coverage: regex baseline"}


def minimize(bundle):
    return [entry["resource"].get("code", {}).get("text", "")
            for entry in bundle["entry"] if entry["resource"]["resourceType"] == "Observation"]
