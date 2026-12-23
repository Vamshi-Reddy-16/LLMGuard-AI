"""Conservative, deterministic text preprocessing."""

from __future__ import annotations

import re
import unicodedata
from typing import List

TOKEN_RE = re.compile(r"\b[\w'-]+\b", re.UNICODE)


def normalize_text(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    text = unicodedata.normalize("NFKC", text)
    text = " ".join(text.split())
    return text.strip()


def tokenize(text: str) -> List[str]:
    return TOKEN_RE.findall(normalize_text(text).lower())


def near_duplicate_key(text: str) -> str:
    return " ".join(tokenize(text))

