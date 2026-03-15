# Memory and Context Strategy

## Memory layers

### 1. Canonical persona pack

Files:
- `persona/private/` for real local data
- `persona/public_demo/` for tracked demo data
- `data/templates/` for setup templates

Use this for:
- stable identity
- values and boundaries
- persistent voice rules

### 2. Episodic memory

SQLite tables:
- `facts`
- `memories`
- `messages`

Use this for:
- notable conversations
- repeated corrections
- preferences discovered over time
- useful style notes

### 3. Working context

Per request:
- profile
- relevant facts
- relevant episodic memories
- recent messages
- current user request

## Privacy model in retrieval

Each fact or memory should carry one of:
- `public`
- `protected`
- `private`
- `sealed`

Retrieval must filter by mode before content reaches the prompt.

## Update rule

If the owner says the persona description is wrong, that is not just memory. It is a canonical persona-pack change and should update the relevant files plus `CHANGELOG.persona.md`.
