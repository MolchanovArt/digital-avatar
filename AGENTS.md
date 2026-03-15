# AGENTS.md

## Project overview

This repository is a privacy-safe starter for building a reusable persona agent.

## Working rules

- Read `README.md` first.
- Keep the architecture simple: Python + OpenAI SDK + SQLite before new infrastructure.
- Never commit real persona data, real memories, or private exports.
- Public repo changes should use templates, schemas, docs, demo data, and tests.
- If you change persona-pack structure or loading, update these together:
  - `data/templates/`
  - `persona/public_demo/`
  - `schemas/`
  - `docs/02-persona-spec.md`
  - `README.md`
  - `evals/persona_cases.jsonl` if behavior changed materially
- Keep visibility tiers explicit.
- Never add automatic real-world actions without an approval gate.

## Commands

Bootstrap:
```bash
python scripts/bootstrap.py
```

Init private persona:
```bash
python scripts/init_persona.py
```

Validate private persona:
```bash
python scripts/validate_persona.py
```

Run tests:
```bash
pytest -q
```

Run evals:
```bash
python scripts/run_evals.py
```

Run the bot:
```bash
python -m persona_agent.telegram_bot
```
