from pathlib import Path

from persona_agent.persona_loader import resolve_persona_pack


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_resolve_prefers_private_files(tmp_path: Path):
    write_file(tmp_path / "data/templates/profile.template.yaml", "identity: {preferred_name: Template}\n")
    write_file(tmp_path / "data/templates/facts.template.yaml", "[]\n")
    write_file(tmp_path / "data/templates/config.template.yaml", "version: 0.1.0\npersona_id: template\n")
    write_file(tmp_path / "persona/public_demo/profile.yaml", "identity: {preferred_name: Demo}\n")
    write_file(tmp_path / "persona/public_demo/facts.yaml", "[]\n")
    write_file(tmp_path / "persona/public_demo/config.yaml", "version: 0.1.0\npersona_id: demo\n")
    write_file(tmp_path / "persona/private/profile.yaml", "identity: {preferred_name: Private}\n")
    write_file(tmp_path / "persona/private/facts.yaml", "[]\n")
    write_file(tmp_path / "persona/private/config.yaml", "version: 0.1.0\npersona_id: private\n")

    resolved = resolve_persona_pack(root=tmp_path)

    assert resolved.sources == {"profile": "private", "facts": "private", "config": "private"}


def test_resolve_falls_back_to_demo_then_template(tmp_path: Path):
    write_file(tmp_path / "data/templates/profile.template.yaml", "identity: {preferred_name: Template}\n")
    write_file(tmp_path / "data/templates/facts.template.yaml", "[]\n")
    write_file(tmp_path / "data/templates/config.template.yaml", "version: 0.1.0\npersona_id: template\n")
    write_file(tmp_path / "persona/public_demo/profile.yaml", "identity: {preferred_name: Demo}\n")
    write_file(tmp_path / "persona/public_demo/facts.yaml", "[]\n")
    write_file(tmp_path / "persona/public_demo/config.yaml", "version: 0.1.0\npersona_id: demo\n")

    resolved = resolve_persona_pack(root=tmp_path)
    assert resolved.sources == {"profile": "demo", "facts": "demo", "config": "demo"}

    (tmp_path / "persona/public_demo/profile.yaml").unlink()
    (tmp_path / "persona/public_demo/facts.yaml").unlink()
    (tmp_path / "persona/public_demo/config.yaml").unlink()

    resolved = resolve_persona_pack(root=tmp_path)
    assert resolved.sources == {"profile": "template", "facts": "template", "config": "template"}
