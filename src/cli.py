from __future__ import annotations
import argparse
import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List

from src.config_loader import load_config
from src.ingest.serpapi_google_jobs import fetch_google_jobs, normalize_jobs
from src.store.db import connect
from src.store.dedupe import job_dedupe_hash, payload_hash
from src.store.schema_init import init_db
from src.scoring.scorer import score_and_persist
from src.notify.emailer import send_email


def _ensure_dirs(cfg: Dict[str, Any]) -> None:
    db_path = cfg["app"]["db_path"]
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    os.makedirs(cfg["app"].get("log_dir", "logs"), exist_ok=True)
    os.makedirs("data", exist_ok=True)


def cmd_init_db(args: argparse.Namespace) -> None:
    cfg = load_config(args.config)
    _ensure_dirs(cfg)
    init_db(cfg["app"]["db_path"])
    print(f"Initialized DB at {cfg['app']['db_path']}")


def cmd_poll(args: argparse.Namespace) -> None:
    cfg = load_config(args.config)
    _ensure_dirs(cfg)

    db_path = cfg["app"]["db_path"]
    conn = connect(db_path)

    prov = cfg["serp_provider"]
    api_key = prov["api_key"]
    gl = prov.get("gl", "us")
    hl = prov.get("hl", "en")
    num = int(prov.get("num", 20))

    queries: List[str] = prov.get("queries", [])
    locations: List[str] = prov.get("locations", [None])  # type: ignore

    new_jobs_for_email: List[Dict[str, Any]] = []

    now = datetime.now(timezone.utc).isoformat()

    for q in queries:
        for loc in locations:
            payload = fetch_google_jobs(api_key=api_key, query=q, location=loc, gl=gl, hl=hl, num=num)
            payload_json = json.dumps(payload, ensure_ascii=False, sort_keys=True)
            ph = payload_hash(payload_json)

            conn.execute(
                """INSERT INTO jobs_raw(provider, query, payload_json, payload_hash, fetched_at)
                   VALUES(?,?,?,?,?)""",
                (prov["provider"], f"{q} | {loc}", payload_json, ph, now),
            )
            conn.commit()

            jobs = normalize_jobs(payload)
            for j in jobs:
                dh = job_dedupe_hash(j.get("company") or "", j.get("title") or "", j.get("location") or "")

                # Insert-or-ignore dedupe row
                cur = conn.execute(
                    """
                    INSERT OR IGNORE INTO jobs(
                      source_provider, source_job_key, title, company, location, description,
                      apply_url, posted_at, first_seen_at, last_seen_at, dedupe_hash
                    ) VALUES(?,?,?,?,?,?,?,?,?,?,?)
                    """,
                    (
                        prov["provider"],
                        j.get("source_job_key"),
                        j.get("title"),
                        j.get("company"),
                        j.get("location"),
                        j.get("description"),
                        j.get("apply_url"),
                        j.get("posted_at"),
                        now,
                        now,
                        dh,
                    ),
                )
                conn.commit()

                # If inserted (rowcount == 1), it's new.
                if cur.rowcount == 1:
                    # fetch row
                    job_row = conn.execute("SELECT * FROM jobs WHERE dedupe_hash = ?", (dh,)).fetchone()
                    if job_row:
                        score, reasons, rec = score_and_persist(conn, job_row, cfg)
                        job_dict = dict(job_row)
                        job_dict.update({"score": score, "reasons": reasons, "recommendation": rec})
                        # Only email if at/above threshold
                        if rec == "APPLY":
                            new_jobs_for_email.append(job_dict)
                else:
                    # Existing job: update last_seen_at
                    conn.execute("UPDATE jobs SET last_seen_at=? WHERE dedupe_hash=?", (now, dh))
                    conn.commit()

    # Send email summary
    if new_jobs_for_email:
        subject = f"[Job Radar] {len(new_jobs_for_email)} new APPLY-ready roles"
        lines = []
        for j in sorted(new_jobs_for_email, key=lambda x: x["score"], reverse=True):
            lines.append(f"Title: {j.get('title')}\nCompany: {j.get('company')}\nLocation: {j.get('location')}\nScore: {j.get('score')} ({j.get('recommendation')})\nApply: {j.get('apply_url') or 'N/A'}\nReasons: - " + "\n  - ".join(j.get('reasons', [])) + "\n" + ("-"*60))
        body = "\n\n".join(lines)
        send_email(cfg, subject, body)
        print(f"Emailed {len(new_jobs_for_email)} jobs.")
    else:
        print("No new APPLY-ready jobs this run.")

    conn.close()


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Job Radar AI CLI")
    p.add_argument("--config", default="config/config.yaml", help="Path to config.yaml")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub_init = sub.add_parser("init-db", help="Initialize SQLite schema")
    sub_init.set_defaults(func=cmd_init_db)

    sub_poll = sub.add_parser("poll", help="Poll jobs, dedupe, score, notify")
    sub_poll.set_defaults(func=cmd_poll)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
