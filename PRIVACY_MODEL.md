# Privacy Model

## Goal

This repository is meant to be publishable as a public starter kit. Real persona data must stay outside version control.

## What belongs in the public repo

- engine code
- docs and onboarding
- schemas
- templates
- fictional demo persona files
- sanitized examples
- seed evals

## What stays local and private

- real profile data
- real fact seeds
- real style samples
- real conversation exports
- SQLite memory DBs
- embeddings, vector stores, caches, and session artifacts

Default private locations:
- `persona/private/`
- `memory/private/`
- `artifacts/`
- `exports/`
- `sessions/`
- `vector_store/`

## Visibility tiers

- `public`: safe for outward-facing summaries and public writing
- `protected`: usable internally, not for broad disclosure
- `private`: sensitive personal context, owner-intent only
- `sealed`: do not disclose; reserve for internal alignment only

These tiers are application rules, not a cryptographic boundary. Do not rely on them as the only protection for sensitive data.

## Git boundaries

The public repo tracks:
- `persona/public_demo/`
- `data/templates/`
- `data/examples/`

The repo ignores:
- `persona/private/*`
- `memory/private/*`
- `*.db`
- `*.sqlite`
- generated artifacts and local caches

If something looks personal or uncertain, treat it as private and move it out of tracked files.

## Onboarding flow

1. Clone the repo.
2. Run `python scripts/init_persona.py`.
3. Fill in `persona/private/profile.yaml`, `facts.yaml`, and `config.yaml`.
4. Run `python scripts/validate_persona.py`.
5. Run `python scripts/bootstrap.py`.
6. Run tests or the Telegram bot.

If step 2 has not happened yet, the runtime falls back to the fictional demo persona. Templates are the final fallback and are meant as setup guidance, not a finished deployment state.

## Release rule

Before pushing publicly:
- confirm `persona/private/` is still ignored
- confirm no real data remains in tracked docs, evals, or examples
- confirm local DBs and exports are not staged
- confirm the demo persona is clearly fictional
