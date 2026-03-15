# Security and Privacy Notes

## Intended protections

- no tracked real persona files
- ignored local private directories
- visibility-filtered retrieval
- approval-gated external-action posture
- fictional demo data for public onboarding

## What this starter does not guarantee

- formal sandboxing for private data
- full prompt-leak resistance
- production-grade access control
- encrypted local storage by default

## Practical rule

Assume anything committed to the public repository is public. If a fact is uncertain or personal, keep it in `persona/private/` or another ignored local path.
