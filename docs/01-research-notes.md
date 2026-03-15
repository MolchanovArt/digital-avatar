# Research Notes

## Core decisions

### 1. Start with one explicit persona agent

The starter should prove a single controllable runtime path before adding orchestration layers.

### 2. Keep identity in files

Canonical persona data should remain inspectable and editable as files, not hidden only in a database.

### 3. Keep memory simple

- canonical persona pack: YAML files
- episodic memory: SQLite
- working context: assembled per request

### 4. Use OpenAI first

OpenAI is the default model interface for this starter. Additional providers or workflow frameworks are later decisions.

### 5. Treat evals as required

Persona quality is easy to overestimate. Seed evals are part of the starter because style, grounding, and privacy regressions are easy to miss.

## Design conclusion

For the public starter, the default shape is:
- one persona agent
- local private persona pack
- OpenAI Responses API
- SQLite memory
- small docs and scripts
- optional Telegram bot

That is enough for an MVP starter without framework sprawl.
