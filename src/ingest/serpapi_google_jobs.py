from __future__ import annotations
from typing import Any, Dict, List, Optional
import requests


SERPAPI_ENDPOINT = "https://serpapi.com/search.json"


def fetch_google_jobs(
    api_key: str,
    query: str,
    location: Optional[str] = None,
    gl: str = "us",
    hl: str = "en",
    num: int = 20,
) -> Dict[str, Any]:
    params = {
        "engine": "google_jobs",
        "q": query,
        "api_key": api_key,
        "gl": gl,
        "hl": hl,
        "num": num,
    }
    if location:
        params["location"] = location

    resp = requests.get(SERPAPI_ENDPOINT, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


def normalize_jobs(provider_payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    #Normalize SerpApi google_jobs payload to internal job dicts.
    out: List[Dict[str, Any]] = []
    results = provider_payload.get("jobs_results") or []
    for r in results:
        title = r.get("title")
        company = (r.get("company_name") or r.get("company"))
        location = r.get("location")
        description = r.get("description") or r.get("snippet")
        posted_at = None
        if isinstance(r.get("detected_extensions"), dict):
            posted_at = r["detected_extensions"].get("posted_at")

        apply_url = None
        # Some payloads include apply_options with links.
        apply_opts = r.get("apply_options") or []
        if apply_opts and isinstance(apply_opts, list):
            apply_url = apply_opts[0].get("link")

        # A provider-specific stable key if available, else fall back to title/company/location
        source_job_key = r.get("job_id") or r.get("id") or f"{company}|{title}|{location}"

        out.append(
            {
                "source_job_key": str(source_job_key),
                "title": title,
                "company": company,
                "location": location,
                "description": description,
                "apply_url": apply_url,
                "posted_at": posted_at,
            }
        )
    return out
