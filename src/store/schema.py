SCHEMA_SQL = """
PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS jobs_raw (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  provider TEXT NOT NULL,
  query TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  payload_hash TEXT NOT NULL,
  fetched_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS jobs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  source_provider TEXT NOT NULL,
  source_job_key TEXT NOT NULL,
  title TEXT,
  company TEXT,
  location TEXT,
  description TEXT,
  apply_url TEXT,
  posted_at TEXT,
  first_seen_at TEXT NOT NULL,
  last_seen_at TEXT NOT NULL,
  dedupe_hash TEXT NOT NULL,
  UNIQUE(dedupe_hash)
);

CREATE TABLE IF NOT EXISTS job_scores (
  job_id INTEGER PRIMARY KEY,
  score INTEGER NOT NULL,
  reasons_json TEXT NOT NULL,
  recommendation TEXT NOT NULL,
  scored_at TEXT NOT NULL,
  FOREIGN KEY(job_id) REFERENCES jobs(id)
);
"""
