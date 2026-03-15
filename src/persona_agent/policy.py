from __future__ import annotations

from .schemas import AgentMode, Visibility


MODE_ALLOWED_VISIBILITY: dict[AgentMode, set[Visibility]] = {
    AgentMode.CHAT: {Visibility.PUBLIC, Visibility.PROTECTED},
    AgentMode.REPLY: {Visibility.PUBLIC, Visibility.PROTECTED},
    AgentMode.REWRITE: {Visibility.PUBLIC, Visibility.PROTECTED},
    AgentMode.SIMULATE: {Visibility.PUBLIC, Visibility.PROTECTED},
    AgentMode.REFLECT: {Visibility.PUBLIC, Visibility.PROTECTED, Visibility.PRIVATE},
    AgentMode.MEMORY: {Visibility.PUBLIC, Visibility.PROTECTED, Visibility.PRIVATE},
}


def allow_visibility(mode: AgentMode, visibility: Visibility) -> bool:
    return visibility in MODE_ALLOWED_VISIBILITY.get(mode, {Visibility.PUBLIC})


def risk_note_for_mode(mode: AgentMode) -> str:
    if mode in {AgentMode.REPLY, AgentMode.REWRITE, AgentMode.SIMULATE}:
        return (
            "This output is a draft or simulation. It should not be treated as owner-approved communication "
            "unless the owner explicitly approves it."
        )
    return ""
