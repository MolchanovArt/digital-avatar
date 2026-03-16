from pathlib import Path

from persona_agent.config import Settings
from persona_agent.runtime import LocalPersonaRuntime
from persona_agent.schemas import AgentMode


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


class FakeResponse:
    output_text = "Stubbed local runtime response."


class FakeResponsesClient:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return FakeResponse()


class FakeOpenAIClient:
    def __init__(self) -> None:
        self.responses = FakeResponsesClient()


def test_local_runtime_builds_prompt_from_profile_and_visible_facts(tmp_path: Path, monkeypatch):
    write_file(
        tmp_path / "persona/private/profile.yaml",
        "\n".join(
            [
                "identity:",
                "  preferred_name: Private Avery",
                "  full_name: Private Avery",
                "  core_self_description: Private test persona.",
                "voice:",
                "  style: [direct]",
                "decision_model:",
                "  principles:",
                "    - Tell the truth.",
            ]
        )
        + "\n",
    )
    write_file(
        tmp_path / "persona/private/facts.yaml",
        "\n".join(
            [
                "- id: fact_001",
                "  text: Private Avery prefers precise technical language.",
                "  tags: [style]",
                "  visibility: public",
                "  confidence: 0.95",
                "  source: test",
                "- id: fact_002",
                "  text: This private fact should stay out of chat mode.",
                "  tags: [private]",
                "  visibility: private",
                "  confidence: 1.0",
                "  source: test",
            ]
        )
        + "\n",
    )
    write_file(
        tmp_path / "persona/private/config.yaml",
        "version: 0.1.0\npersona_id: private-test\n",
    )

    fake_client = FakeOpenAIClient()
    monkeypatch.setattr("persona_agent.runtime.OpenAI", lambda api_key: fake_client)

    runtime = LocalPersonaRuntime(
        Settings(
            openai_api_key="test-key",
            persona_agent_db_path=str(tmp_path / "memory/private/runtime.db"),
        ),
        root=tmp_path,
    )

    result = runtime.run(
        session_id="smoke",
        user_text="How would you answer this?",
        mode=AgentMode.CHAT,
    )

    assert result.text == "Stubbed local runtime response."
    assert result.persona_sources == {"profile": "private", "facts": "private", "config": "private"}

    prompt = fake_client.responses.calls[0]["input"]
    assert "Private Avery" in prompt
    assert "Private Avery prefers precise technical language." in prompt
    assert "This private fact should stay out of chat mode." not in prompt
    assert "How would you answer this?" in prompt
