from persona_agent.cli import main
from persona_agent.config import Settings


def test_cli_reports_missing_openai_api_key(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(
        "persona_agent.cli.get_settings",
        lambda: Settings(
            persona_agent_db_path=str(tmp_path / "memory/private/test.db"),
        ),
    )

    exit_code = main(["chat", "--message", "Hello"])
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "OPENAI_API_KEY is not set." in captured.err
    assert "python -m persona_agent chat --message \"Hello\"" in captured.err
