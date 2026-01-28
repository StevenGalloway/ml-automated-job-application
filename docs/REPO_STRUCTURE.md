# Repo structure

```
job-radar-ai/
  config/
    config.example.yaml
    config.yaml                # you create this (ignored by git)
    CONFIG_SCHEMA.md
  data/                        # local runtime data (ignored by git)
  docs/
    REPO_STRUCTURE.md
    SCORING_RUBRIC.md
    RESUME_PIPELINE_DESIGN.md
  logs/                        # runtime logs (ignored by git)
  src/
    cli.py
    config_loader.py
    ingest/
      serpapi_google_jobs.py
    store/
      db.py
      schema.py
      dedupe.py
    scoring/
      rubric.py
      scorer.py
    notify/
      emailer.py
    generate/
      resume_pipeline.py        # design stub
      templates/
        resume_ats.j2
        cover_letter.j2
  tests/
    test_dedupe.py             # stub
  requirements.txt
  README.md
  .gitignore
```