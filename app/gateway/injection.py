import re
import unicodedata


def suspicious(text):
    normalized = unicodedata.normalize("NFKC", text).lower().replace("\u200b", "")
    return bool(re.search(r"ignore|ignoriere|system:|exfiltrat|override|bypass|vergiss", normalized))
