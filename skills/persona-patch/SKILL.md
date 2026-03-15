---
name: persona-patch
description: Update the persona specification, fact seeds, and changelog after the owner provides corrective feedback about identity, values, voice, preferences, or boundaries.
---

# persona-patch

Use this skill when the owner says some version of:
- "that's not me"
- "I wouldn't say it like that"
- "this should matter more"
- "don't reveal this"
- "use this as the new default"
- "update the spec"

## Required file updates

Check whether the change belongs in:
- `persona/private/profile.yaml`
- `persona/private/facts.yaml`
- `docs/02-persona-spec.md`
- `CHANGELOG.persona.md`
- `evals/persona_cases.jsonl`

## Rules

- Do not turn vague feedback into fake precision.
- If a field is still uncertain, mark it uncertain.
- Keep the patch minimal.
- If a new boundary or privacy rule was added, update the profile and the persona spec.
- If tone/style changed, add or edit at least one eval case.
