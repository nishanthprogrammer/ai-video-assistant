import re

SUMMARY_PATTERNS = [
    r"\bsummar(?:y|ize|ise)(?:\s+(?:this|the)\s+video)?\b",
    r"\boverview\b",
    r"\bmain points?\b",
    r"\bkey points?\b",
    r"\bwhat is this video about\b",
    r"\bwhat does this video cover\b",
    r"\bwhat(?:'s| is) covered\b",
    r"\btl;?dr\b",
    r"\brecap\b",
    r"\bgist\b",
    r"\bhighlights?\b",
    r"\bbrief(?:ly)?\s+(?:explain|describe)\b",
]

_COMPILED = [re.compile(p, re.IGNORECASE) for p in SUMMARY_PATTERNS]


def is_summary_question(question: str) -> bool:
    normalized = question.strip()
    return any(pattern.search(normalized) for pattern in _COMPILED)
