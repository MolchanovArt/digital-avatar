# Launch Checklist

- Confirm no real persona data remains in tracked files.
- Confirm `persona/private/` and `memory/private/` are ignored.
- Confirm the demo persona is clearly fictional.
- Confirm `.env.example` does not contain live secrets.
- Run `python scripts/init_persona.py` on a clean clone.
- Run `python scripts/validate_persona.py --persona-dir persona/public_demo`.
- Run `pytest -q`.
- Run `python scripts/bootstrap.py`.
- Confirm README quickstart matches the actual commands.
- Confirm docs describe limitations honestly.
