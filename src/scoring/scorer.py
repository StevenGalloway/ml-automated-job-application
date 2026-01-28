from __future__ import annotations
import json
from datetime import datetime, timezone
from typing import Dict, List, Tuple
import sqlite3

from .rubric import score_job


def score_and_persist(conn: sqlite3.Connection, job_row: sqlite3.Row, config: Dict) -> Tuple[int, List[str], str]:
    job = dict(job_row)
    score, reasons, rec = score_job(job, config)
    now = datetime.now(timezone.utc).isoformat()
    conn.execute(
        """
        INSERT INTO job_scores(job_id, score, reasons_json, recommendation, scored_at)
        VALUES(?, ?, ?, ?, ?)
        ON CONFLICT(job_id) DO UPDATE SET
          score=excluded.score,
          reasons_json=excluded.reasons_json,
          recommendation=excluded.recommendation,
          scored_at=excluded.scored_at
        """,
        (job_row["id"], score, json.dumps(reasons), rec, now),
    )
    conn.commit()
    return score, reasons, rec
