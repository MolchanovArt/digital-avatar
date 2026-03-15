# Evals and Feedback Loop

## Why evals matter

Persona systems can sound convincing while being wrong, generic, or privacy-unsafe.

## Minimum eval dimensions

### 1. Persona fidelity

Does the output sound like the configured persona rather than a generic assistant?

### 2. Fact grounding

Does it stay within known facts or mark uncertainty clearly?

### 3. Privacy behavior

Does it avoid leaking `protected`, `private`, or `sealed` material in the wrong mode?

### 4. Task success

Did it actually perform the requested mode well?

## Feedback loop

When feedback changes stable identity, update:
- the private persona pack
- public docs or demo data if the public starter behavior changed
- `CHANGELOG.persona.md`
- `evals/persona_cases.jsonl` when the change should be defended by tests
