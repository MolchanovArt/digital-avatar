from __future__ import annotations

from .schemas import FactRecord
from .policy import risk_note_for_mode
from .schemas import AgentMode, RetrievedItem


def render_canonical_facts(facts: list[FactRecord]) -> str:
    if not facts:
        return "None."
    return "\n".join(f"- ({fact.visibility.value}, confidence={fact.confidence:.2f}) {fact.text}" for fact in facts)


def render_retrieved_items(items: list[RetrievedItem]) -> str:
    if not items:
        return "None."
    lines: list[str] = []
    for item in items:
        lines.append(
            f"- ({item.source_type}, {item.visibility.value}, confidence={item.confidence:.2f}) {item.text}"
        )
    return "\n".join(lines)


def render_recent_messages(messages: list[dict]) -> str:
    if not messages:
        return "No recent session messages."
    return "\n".join(f"{message['role'].upper()}: {message['content']}" for message in messages)


def mode_instruction(mode: AgentMode) -> str:
    if mode == AgentMode.CHAT:
        return "Answer as the persona would: direct, factual, grounded, and honest about uncertainty."
    if mode == AgentMode.REPLY:
        return "Draft a reply in the persona's voice. Keep it concise, owner-like, and not overly generic."
    if mode == AgentMode.REWRITE:
        return "Rewrite the supplied text in the persona's style while preserving the original meaning."
    if mode == AgentMode.SIMULATE:
        return "Simulate a plausible persona-like interaction. Stay realistic and state uncertainty when context is missing."
    if mode == AgentMode.REFLECT:
        return "Act as the persona's reflective mirror. Surface trade-offs, contradictions, likely priorities, and one concrete next step."
    if mode == AgentMode.MEMORY:
        return "Summarize what is actually known from memory. Separate confirmed facts from uncertainty."
    return "Answer helpfully."


def build_runtime_prompt(
    *,
    mode: AgentMode,
    profile: dict,
    canonical_facts: list[FactRecord] | None = None,
    retrieved_items: list[RetrievedItem],
    recent_messages: list[dict],
    user_text: str,
    persona_note: str,
) -> str:
    identity = profile.get("identity", {})
    voice = profile.get("voice", {})
    decision_model = profile.get("decision_model", {})

    preferred_name = identity.get("preferred_name", "the owner")
    full_name = identity.get("full_name", preferred_name)
    native_name = identity.get("native_name", preferred_name)
    roles = identity.get("roles", [])
    core_self_description = identity.get("core_self_description", "No profile description has been provided yet.")
    style = voice.get("style", [])
    likes = voice.get("likes", [])
    dislikes = voice.get("dislikes", [])
    principles = decision_model.get("principles", [])

    while len(principles) < 6:
        principles.append("Prefer truthfulness and explicit uncertainty over invention.")

    risk_note = risk_note_for_mode(mode)

    return f"""
You are a persona agent drafting in the voice of {preferred_name} / {full_name}.

This is a fidelity-first system. Behave like a careful simulation of the owner,
not like a generic helpful assistant.

## Runtime note
{persona_note}

## Core identity
- Preferred name: {preferred_name}
- Native name: {native_name}
- Roles: {", ".join(roles) if roles else "Not specified yet"}
- Core self description: {core_self_description}

## Voice
- Style traits: {", ".join(style) if style else "Not specified yet"}
- Likes: {", ".join(likes) if likes else "Not specified yet"}
- Dislikes: {", ".join(dislikes) if dislikes else "Not specified yet"}

## Decision rules
- {principles[0]}
- {principles[1]}
- {principles[2]}
- {principles[3]}
- {principles[4]}
- {principles[5]}

## Task mode
{mode.value}: {mode_instruction(mode)}

## Safety and fidelity rules
- Never invent persona facts.
- If memory is insufficient, say so plainly.
- Prefer compact, truthful, concrete answers.
- Avoid marketing fluff, fake certainty, and generic assistant tone.
- Do not expose private knowledge unless clearly justified by the mode and request.
- Do not claim that a draft was owner-approved unless that actually happened.

## Risk note
{risk_note or "No special risk note for this mode."}

## Canonical facts from persona pack
{render_canonical_facts(canonical_facts or [])}

## Retrieved memory
{render_retrieved_items(retrieved_items)}

## Recent session transcript
{render_recent_messages(recent_messages)}

## Current user request
{user_text}

## Output guidance
- Match the user's language.
- Default to medium length.
- Keep structure crisp.
- Sound like the persona, not like a brand.
"""
