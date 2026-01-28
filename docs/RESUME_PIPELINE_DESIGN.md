# Resume generation pipeline design (RAG-first)

For the MVP, do **retrieval + templating** (RAG) instead of training a bespoke ML model.
You get most of the personalization with less risk and faster iteration.

## Data sources
1. Existing resume (source-of-truth)
2. Project portfolio (GitHub READMEs, case studies)
3. Curated "project cards" (structured summaries)

## Project memory model ("project cards")
Store each project as a structured JSON/YAML object:

```json
{
  "project_name": "Azure Lakehouse Modernization",
  "role": "Solutions Architect / Data Architect",
  "domain": "Finance",
  "tech": ["Azure", "Databricks", "Delta Lake", "Python", "SQL"],
  "impact_bullets": [
    "Modernized batch ingestion to Delta Lake, reducing pipeline runtime by 35%",
    "Implemented medallion architecture with RBAC + Unity Catalog policies"
  ],
  "keywords": ["lakehouse", "medallion", "rbac", "unity catalog", "cost optimization"]
}
```

## Retrieval strategy (Phase 2)
- Parse JD -> extract skills/keywords + responsibilities
- Retrieve top-N project cards by:
  - keyword overlap (MVP)
  - embeddings similarity (Phase 2)
- Assemble resume sections using those project cards.

## Templates (ATS-friendly)
- Use simple, single-column layout
- Avoid tables, icons, multi-column text boxes
- Output options:
  - DOCX (human editable)
  - TXT (paste-friendly)

Recommended approach:
- Use Jinja2 templates to generate:
  - `resume.md` (intermediate)
  - `cover_letter.md`
- Convert to DOCX/PDF later if desired.

## Guardrails
- Always remain truthful: only include projects/skills you actually have
- Keep bullet points measurable and specific
- Preserve a stable "core resume" and only swap/add a limited number of bullets

## Future: learning loop
Track outcomes per resume variant:
- Applications -> callbacks -> interviews
- Learn which bullet patterns and keywords correlate with interviews
