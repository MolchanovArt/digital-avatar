# Next Steps

## Phase 0 — privacy-safe packaging

- Keep the public/private split stable and documented.
- Exercise the onboarding flow on a clean clone.
- Add one smoke test that proves demo fallback works end to end without private files.

## Phase 1 — minimal personality-chat MVP

- Tighten the single runtime path: input -> context assembly -> OpenAI call -> response.
- Add one minimal CLI or script entrypoint for non-Telegram local testing.
- Expand prompt and retrieval tests around demo and private pack loading.

## Phase 2 — rewrite / reply

- Improve mode-specific prompting for rewrite and reply.
- Add eval cases for preserving meaning, tone, and approval boundaries.
- Add owner-facing examples for draft disclaimers.

## Phase 3 — simulation / reflect

- Improve simulation realism and reflect-mode trade-off handling.
- Add evals for uncertainty handling and privacy-safe reasoning.
- Add explicit guidance for when simulation should refuse or caveat.

## Phase 4 — memory feedback loops

- Turn memory extraction into a clearer opt-in workflow.
- Add a review step before identity-affecting memory updates become canonical.
- Separate stable facts from episodic notes more explicitly in retrieval.

## Optional later — LangGraph

- Revisit LangGraph only if the runtime needs checkpoints, interrupts, or long-running workflows.
- Keep the plain-Python path as the default until that pressure is real.
