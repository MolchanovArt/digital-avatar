# End-to-End Pipeline

## Runtime path

1. route the request into a mode
2. resolve persona files
3. load profile and facts
4. retrieve relevant facts and memory
5. build the runtime prompt
6. call OpenAI
7. optionally extract/store memory
8. return the response

## Loader priority

The runtime resolves persona files in this order:
1. `persona/private/*`
2. `persona/public_demo/*`
3. `data/templates/*`

This keeps the starter usable on first clone without requiring tracked private data.

## Why this is enough for MVP

It supports:
- one persona agent
- one model interface
- one local memory store
- one simple context-assembly path

It does not require workflow graphs, background jobs, or framework-heavy orchestration.
