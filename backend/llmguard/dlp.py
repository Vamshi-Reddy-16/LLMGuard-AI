"""Bounded, non-network sensitive-data inspection and redaction."""
from __future__ import annotations
import re
PATTERNS=[('email',re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'),'[EMAIL_REDACTED]'),('phone',re.compile(r'(?<!\d)(?:\+?\d[\d ()-]{7,}\d)(?!\d)'),'[PHONE_REDACTED]'),('jwt',re.compile(r'\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b'),'[TOKEN_REDACTED]'),('private_key',re.compile(r'-----BEGIN [A-Z ]+ PRIVATE KEY-----'),'[PRIVATE_KEY_MARKER_REDACTED]'),('api_key',re.compile(r'\b(?:sk|AIza|ghp|lga)_[A-Za-z0-9_-]{12,}\b'),'[API_KEY_REDACTED]'),('password_field',re.compile(r'(?i)(password|passwd|secret)\s*[:=]\s*[^\s,;]{4,}'),'[PASSWORD_FIELD_REDACTED]')]
def inspect(text,max_chars=100_000):
    if not isinstance(text,str) or len(text)>max_chars: raise ValueError('text exceeds privacy inspection limit')
    findings=[]
    for category,pattern,replacement in PATTERNS:
        for match in pattern.finditer(text): findings.append({'category':category,'rule_id':'dlp_'+category,'start':match.start(),'end':match.end(),'replacement':replacement,'action':'redact'})
    findings.sort(key=lambda x:(x['start'],x['end'])); redacted=text
    for item in reversed(findings): redacted=redacted[:item['start']]+item['replacement']+redacted[item['end']:]
    return {'findings':findings,'redacted_text':redacted,'match_count':len(findings),'contains_suspected_sensitive_data':bool(findings)}
def mask(text): return inspect(text)['redacted_text']
