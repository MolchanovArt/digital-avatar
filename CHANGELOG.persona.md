# Persona Changelog

Use this file to record persona-pack changes that affect behavior, boundaries, or public examples.

## 2026-03-16 — public starter reset
- Removed tracked real-person persona files from the repository
- Added templates, schemas, onboarding, and validation for local private persona packs
- Added a fictional public demo persona for onboarding and smoke testing
- Renamed the runtime package from `art_avatar` to `persona_agent`
- Reframed docs and evals around a reusable starter rather than one named individual

## 2026-03-16 — local CLI MVP
- Added `python -m persona_agent chat --message "..."` for a minimal local end-to-end runtime
- Added `python -m persona_agent rewrite --text "..."` as a small local draft mode
- Kept persona resolution aligned to `persona/private/`, `persona/public_demo/`, then templates
- Updated prompt assembly to include canonical persona-pack facts directly for local smoke testing
- Added tests for persona resolution, CLI missing-key handling, and a local runtime smoke path
