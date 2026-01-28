from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Tuple
import re
from datetime import datetime, timezone
from dateutil import parser as date_parser


def _contains_any(haystack: str, needles: List[str]) -> bool:
    h = (haystack or "").lower()
    return any(n.lower() in h for n in needles if n)


def _count_matches(text: str, terms: List[str]) -> int:
    t = (text or "").lower()
    count = 0
    for term in terms:
        term = (term or "").strip().lower()
        if not term:
            continue
        if term in t:
            count += 1
    return count


def _freshness_points(posted_at: str | None) -> Tuple[int, str | None]:
    """Best-effort freshness scoring. Many providers return relative strings; we try to parse."""
    if not posted_at:
        return 0, None

    # Common relative forms: "3 days ago", "24 hours ago"
    m = re.search(r"(\d+)\s+(day|days|hour|hours)\s+ago", posted_at.lower())
    if m:
        n = int(m.group(1))
        unit = m.group(2)
        if "hour" in unit:
            return 10, f"Freshness: {posted_at} (+10)"
        if n <= 3:
            return 10, f"Freshness: {posted_at} (+10)"
        if n <= 7:
            return 5, f"Freshness: {posted_at} (+5)"
        return 0, f"Freshness: {posted_at} (+0)"

    # Try absolute parsing
    try:
        dt = date_parser.parse(posted_at)
        if not dt.tzinfo:
            dt = dt.replace(tzinfo=timezone.utc)
        age_days = (datetime.now(timezone.utc) - dt).days
        if age_days <= 3:
            return 10, f"Freshness: {age_days} days (+10)"
        if age_days <= 7:
            return 5, f"Freshness: {age_days} days (+5)"
    except Exception:
        pass
    return 0, None


def score_job(job: Dict, config: Dict) -> Tuple[int, List[str], str]:
    """Return (score, reasons, recommendation)."""
    title = job.get("title") or ""
    company = job.get("company") or ""
    location = job.get("location") or ""
    desc = job.get("description") or ""

    matching = config.get("matching", {})
    profile = config.get("profile", {})

    title_blacklist = matching.get("title_blacklist", []) or []
    company_blocklist = matching.get("company_blocklist", []) or []

    if _contains_any(title, title_blacklist):
        return 0, [f"Rejected: title contains blacklist term ({title})"], "SKIP"
    if company and any(company.lower() == c.lower() for c in company_blocklist):
        return 0, [f"Rejected: company is blocklisted ({company})"], "SKIP"

    reasons: List[str] = []
    score = 0

    core_skills = profile.get("core_skills", []) or []
    wl = matching.get("title_whitelist", []) or []

    # 1) Skill match (0–45)
    title_hits = _count_matches(title, core_skills)
    desc_hits = _count_matches(desc, core_skills)
    raw = min(45, (title_hits * 6) + (desc_hits * 3))  # calibrated rough weights
    if raw:
        reasons.append(f"Skill match: title_hits={title_hits}, desc_hits={desc_hits} (+{raw})")
    score += raw

    # 2) Title fit (0–20)
    tf = 0
    if _contains_any(title, wl):
        tf += 10
        reasons.append("Title fit: whitelist match (+10)")
    if _contains_any(title, ["senior", "lead", "principal", "staff", "architect", "director", "head"]):
        tf += 10
        reasons.append("Title fit: seniority indicator (+10)")
    score += tf

    # 3) Domain match (0–15)
    dm = 0
    domains = profile.get("domains", []) or []
    if domains:
        domain_hits = _count_matches(desc, domains)
        dm = min(15, domain_hits * 5)
        if dm:
            reasons.append(f"Domain match: hits={domain_hits} (+{dm})")
    score += dm

    # 4) Remote preference (0–10)
    rp = 0
    if matching.get("remote_preference", False):
        if _contains_any(title + " " + location + " " + desc, ["remote", "work from home", "wfh"]):
            rp = 10
            reasons.append("Remote preference: remote detected (+10)")
        elif _contains_any(title + " " + location + " " + desc, ["hybrid"]):
            rp = 5
            reasons.append("Remote preference: hybrid detected (+5)")
    score += rp

    # 5) Freshness (0–10)
    fp, fr = _freshness_points(job.get("posted_at"))
    if fr:
        reasons.append(fr)
    score += fp

    score = max(0, min(100, int(score)))
    min_score = int(matching.get("min_score_to_notify", 70))
    recommendation = "APPLY" if score >= min_score else "REVIEW"
    return score, reasons, recommendation
