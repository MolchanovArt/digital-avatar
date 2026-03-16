# Persona Agent Starter

A minimal starter kit for building a privacy-safe persona agent with:
- OpenAI as the default model interface,
- plain Python runtime code,
- SQLite memory,
- local private persona packs outside git,
- a minimal local CLI for smoke testing,
- tracked templates and a fictional demo persona for onboarding.

This repository is intentionally conservative. It is not a framework showcase, a multi-agent platform, or a hosted service skeleton.

## What is public vs private

Tracked in the public repo:
- engine code in `src/persona_agent/`
- docs, schemas, templates, and evals
- `persona/public_demo/` fictional demo persona
- `data/examples/` sanitized examples

Kept local and ignored:
- `persona/private/` real profile, facts, and config
- `memory/private/` SQLite DBs and local memory artifacts
- exports, sessions, vector stores, and other generated state

Read `PRIVACY_MODEL.md` before adding real persona data.

## Quickstart

### 1. Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 2. Configure environment

Copy `.env.example` to `.env` and fill in at least:

```bash
OPENAI_API_KEY=...
```

Optional:
- `TELEGRAM_BOT_TOKEN` for the bot entrypoint
- `PERSONA_AGENT_*` overrides if you want custom file locations

### 3. Initialize a private persona pack

```bash
python scripts/init_persona.py
python scripts/validate_persona.py
```

This creates `persona/private/profile.yaml`, `facts.yaml`, and `config.yaml` from templates without overwriting existing files.

### 4. Run the local CLI MVP

Chat:

```bash
python -m persona_agent chat --message "What kind of system are you trying to build?"
```

Rewrite:

```bash
python -m persona_agent rewrite --text "Thanks for the note. I will think about it."
```

The CLI prints:
- which persona source was resolved for `profile`, `facts`, and `config`
- which files were used
- the runtime note explaining whether the source was `private`, `public_demo`, or `template`
- the model response

If you have not initialized `persona/private/` yet, the CLI falls back to `persona/public_demo/`. If `OPENAI_API_KEY` is missing, it exits cleanly with a short setup hint instead of a stack trace.

### 5. Bootstrap local memory and retrieval (optional)

```bash
python scripts/bootstrap.py
```

By default the loader prefers:
1. `persona/private/*`
2. `persona/public_demo/*`
3. `data/templates/*`

If no private pack exists yet, the starter falls back to the public demo persona instead of crashing.

This step seeds canonical facts into SQLite for retrieval-heavy paths. The local CLI MVP does not require it.

### 6. Run tests and evals

```bash
pytest -q
python scripts/run_evals.py
```

### 7. Run the Telegram bot

```bash
python -m persona_agent.telegram_bot
```

Available commands:
- `/chat <message>`
- `/reply <message>`
- `/rewrite <text>`
- `/simulate <scenario>`
- `/reflect <problem>`
- `/memory <query>`
- `/profile`

## Persona pack layout

```text
persona/
├── private/          # ignored local files for real persona data
└── public_demo/      # tracked fictional demo persona

data/
├── templates/        # starter templates copied into private packs
└── examples/         # sanitized public examples

memory/
├── private/          # ignored local DBs and memory artifacts
└── demo/             # optional demo memory space
```

## Starter architecture

The runtime path stays intentionally small:

1. load profile + facts from the resolved persona pack
2. assemble a prompt for local CLI chat/rewrite
3. call the OpenAI Responses API
4. optionally seed/retrieve memory through SQLite-backed paths
5. return the draft

LangGraph is documented as a later upgrade path, not the default.

## Included vs intentionally not included

Included:
- one persona-agent runtime path
- OpenAI model calls
- local CLI chat and rewrite entrypoints
- SQLite-backed memory
- privacy-aware visibility tiers
- Telegram bot entrypoint
- demo data, templates, schemas, and onboarding scripts

Not included:
- hosted deployment setup
- background workers
- multi-agent orchestration by default
- automatic real-world actions
- production auth, billing, or admin tooling

## Launch caveats

- This starter is safe to publish only if real persona data stays in ignored local paths.
- The demo persona is fictional and should not be treated as a real person.
- Privacy rules exist, but they are still application-level logic, not a formal security boundary.
- Evals are seed-level. You still need owner-specific evals before trusting a real deployment.
