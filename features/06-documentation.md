# Documentation

**Status:** ✅ Done (ongoing)
**Started:** 2026-10-15 · **Last updated:** 2026-11-12
**Files:** `README.md`, `CLAUDE.md`, `JOB_APIS.md`, `features/`

## Why
Keep the plan, architecture, and history written down so future me (and Claude) know where things stand.

## Done
- [x] 2026-10-15: First `README.md`.
- [x] 2026-10-26: Full README: architecture, tech stack, roadmap (Phases 1–5), AI match design, DB schema plan, deployment, getting started.
- [x] 2026-10-27: `CLAUDE.md`: project briefing for Claude Code, including the rule "explain everything like I'm a beginner".
- [x] 2026-10-27: `features/` folder: one file per feature with Done / To do history.
- [x] 2026-11-05: README "Free Job Data APIs" section: 8 free job sources (Remotive, Arbeitnow, Himalayas, The Muse, Greenhouse, Lever, Adzuna, JSearch) with endpoint, auth, params, example `curl`, response fields, terms, and a field-mapping table to our job shape.
- [x] 2026-11-12: `JOB_APIS.md`: detailed Node + Express guide for 11 free job APIs (Remotive, RemoteOK, Himalayas, Jobicy, Arbeitnow, The Muse, Greenhouse, Lever, Adzuna, Jooble, JSearch): endpoints, params, limits/terms, example responses, a fetcher per source, shared `fetchJson` helper, normalization to one job shape, Express preview route, `node-cron` schedule, error handling and HTML sanitizing.

## To do
- [ ] Update README "Getting Started" with Jobs API setup steps.
- [ ] Update a feature file every time something is finished.

## What I learned
- **README = the plan and how to run the project. `features/` = what actually happened, and when.**
