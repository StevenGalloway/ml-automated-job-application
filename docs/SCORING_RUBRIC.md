# Scoring rubric (MVP)

The goal is an explainable fit score with reasons, not a black-box model.

## Inputs
- Job title, company, location, description (text)
- Profile: core skills, domains, seniority preference
- Matching rules: allow/deny lists

## Hard filters (fail-fast)
- Title contains any blacklist term => score = 0, reject
- Company in blocklist => score = 0, reject

## Score components (0–100)

1. **Skill match (0–45)**
   - Count of matched `profile.core_skills` terms in (title + description)
   - Weighted: title matches count 2x description matches

2. **Title fit (0–20)**
   - If any `matching.title_whitelist` appears in title => +10
   - If title suggests seniority (Senior/Lead/Principal/Staff/Architect/Director) => +10

3. **Domain match (0–15)**
   - If any `profile.domains` keyword appears in description => +5 to +15

4. **Location/remote preference (0–10)**
   - If remote preference enabled and job seems remote => +10
   - Hybrid => +5

5. **Freshness boost (0–10)**
   - If posted within last 3 days => +10
   - 4–7 days => +5
   - older => +0

## Output
- `score`: integer 0–100
- `reasons`: human-readable bullet list explaining boosts/deductions
- `recommendation`: APPLY if score >= threshold; REVIEW otherwise

## Notes
- This rubric is intentionally simple and transparent for v1.
- Phase 2 can replace skill match with embeddings similarity (semantic match).
