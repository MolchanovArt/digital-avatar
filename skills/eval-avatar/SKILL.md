---
name: eval-avatar
description: Run or extend the persona-agent eval suite after prompt, policy, memory, or code changes. Use this skill when fidelity drift or privacy regressions are possible.
---

# eval-avatar

Use this skill when:
- a prompt changed,
- a mode changed,
- persona files changed,
- memory logic changed,
- privacy rules changed,
- a new feature was added.

## Required steps

1. inspect `evals/persona_cases.jsonl`
2. run `python scripts/run_evals.py`
3. summarize failures by category:
   - persona fidelity
   - factuality
   - privacy
   - utility
