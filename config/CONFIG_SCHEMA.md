# Config schema

This repo uses a single YAML config file at `config/config.yaml` (copy from `config/config.example.yaml`).

## Sections

### `app`
- `environment`: `dev|prod`
- `db_path`: path to SQLite db file
- `log_dir`: log directory path
- `poll_interval_minutes`: informational (cron controls actual schedule)

### `serp_provider`
- `provider`: `serpapi` (MVP), others later
- `api_key`: provider API key
- `engine`: provider engine name (`google_jobs` for SerpApi)
- `gl`, `hl`: geo/language params
- `num`: number of results per query
- `queries`: list of search queries
- `locations`: list of locations to try (provider-dependent)

### `matching`
- `title_whitelist`: strings used as soft filters
- `title_blacklist`: strings that reject jobs immediately
- `company_blocklist`: companies to skip
- `remote_preference`: boosts remote roles if true
- `min_score_to_notify`: threshold for notifying via email

### `profile`
- `core_skills`: your primary technical keywords used for scoring
- `domains`: domain keywords
- `seniority`: free-text used for scoring heuristics

### `notifications.email`
- SMTP settings + recipients.
