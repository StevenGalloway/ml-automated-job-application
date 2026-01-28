from __future__ import annotations
import hashlib
import re


def normalize_text(s: str) -> str:
    s = (s or "").strip().lower()
    s = re.sub(r"\s+", " ", s)
    return s


def job_dedupe_hash(company: str, title: str, location: str) -> str:
    # Intentionally simple and stable for MVP.
    base = "|".join([normalize_text(company), normalize_text(title), normalize_text(location)])
    return hashlib.sha256(base.encode("utf-8")).hexdigest()


def payload_hash(payload_json: str) -> str:
    return hashlib.sha256(payload_json.encode("utf-8")).hexdigest()
