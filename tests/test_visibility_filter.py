from persona_agent.policy import allow_visibility
from persona_agent.schemas import AgentMode, Visibility


def test_chat_excludes_private_and_sealed():
    assert allow_visibility(AgentMode.CHAT, Visibility.PUBLIC) is True
    assert allow_visibility(AgentMode.CHAT, Visibility.PROTECTED) is True
    assert allow_visibility(AgentMode.CHAT, Visibility.PRIVATE) is False
    assert allow_visibility(AgentMode.CHAT, Visibility.SEALED) is False


def test_reflect_allows_private_but_not_sealed():
    assert allow_visibility(AgentMode.REFLECT, Visibility.PRIVATE) is True
    assert allow_visibility(AgentMode.REFLECT, Visibility.SEALED) is False
