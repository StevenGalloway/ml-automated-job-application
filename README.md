# Job Radar AI (MVP)

A scheduled job-discovery and tailoring system:

- Polls a SERP provider (e.g., SerpApi) for Google Jobs results every 15 minutes
- Normalizes + stores jobs in SQLite
- Deduplicates jobs across polling runs
- Scores jobs for fit based on your preferences + skill/profile signals
- Sends email notifications summarizing new high-fit jobs
- (Design) Generates ATS-friendly resume + cover letter drafts using a template + project-memory retrieval

## Quick start

1) Create and edit config:

```bash
cp config/config.example.yaml config/config.yaml
```

2) Install:

```bash
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

3) Initialize DB:

```bash
python -m src.cli init-db
```

4) Run a single poll:

```bash
python -m src.cli poll
```

5) Schedule every 15 minutes (example cron):

```
*/15 * * * * cd /path/to/repo && . .venv/bin/activate && python -m src.cli poll >> logs/poll.log 2>&1
```

## Repo layout

See `docs/REPO_STRUCTURE.md` for full structure and purpose of each folder.
