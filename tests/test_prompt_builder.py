from pathlib import Path

from persona_agent.persona_loader import load_profile
from persona_agent.prompts import build_runtime_prompt
from persona_agent.schemas import AgentMode


def test_prompt_contains_identity_and_user_request():
    profile = load_profile(Path("persona/public_demo/profile.yaml"))
    prompt = build_runtime_prompt(
        mode=AgentMode.CHAT,
        profile=profile,
        retrieved_items=[],
        recent_messages=[],
        user_text="Привет, как ты смотришь на агентные системы?",
        persona_note="Using the public demo persona pack because no private persona pack was found.",
    )
    assert "Avery" in prompt
    assert "агент" in prompt.lower()
    assert "Never invent persona facts." in prompt
