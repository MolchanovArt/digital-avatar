from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from .config import Settings

REPO_ROOT = Path(__file__).resolve().parents[2]

PATH_PRIORITY: dict[str, list[tuple[str, Path]]] = {
    "profile": [
        ("private", Path("persona/private/profile.yaml")),
        ("demo", Path("persona/public_demo/profile.yaml")),
        ("template", Path("data/templates/profile.template.yaml")),
    ],
    "facts": [
        ("private", Path("persona/private/facts.yaml")),
        ("demo", Path("persona/public_demo/facts.yaml")),
        ("template", Path("data/templates/facts.template.yaml")),
    ],
    "config": [
        ("private", Path("persona/private/config.yaml")),
        ("demo", Path("persona/public_demo/config.yaml")),
        ("template", Path("data/templates/config.template.yaml")),
    ],
}


@dataclass(frozen=True)
class ResolvedPersonaPack:
    profile_path: Path
    facts_path: Path
    config_path: Path
    sources: dict[str, str]

    @property
    def is_private(self) -> bool:
        return all(source in {"private", "override"} for source in self.sources.values())

    def runtime_note(self) -> str:
        if "template" in self.sources.values():
            return "Using setup templates. Run `python scripts/init_persona.py` and fill in persona/private/ files."
        if "demo" in self.sources.values():
            return "Using the public demo persona pack because no private persona pack was found."
        if "override" in self.sources.values():
            return "Using explicit persona file path overrides from the environment."
        return "Using a private local persona pack."


def repo_root() -> Path:
    return REPO_ROOT


def _resolve_override(path_text: str, root: Path) -> Path:
    path = Path(path_text)
    if not path.is_absolute():
        path = root / path
    if not path.exists():
        raise FileNotFoundError(f"Persona file override does not exist: {path}")
    return path


def _resolve_kind(kind: str, root: Path, override: str | None = None) -> tuple[Path, str]:
    if override:
        return _resolve_override(override, root), "override"
    for source, relative_path in PATH_PRIORITY[kind]:
        candidate = root / relative_path
        if candidate.exists():
            return candidate, source
    raise FileNotFoundError(f"Could not resolve a persona {kind} file.")


def resolve_persona_pack(settings: Settings | None = None, root: Path | None = None) -> ResolvedPersonaPack:
    base = root or repo_root()
    profile_path, profile_source = _resolve_kind(
        "profile",
        base,
        override=settings.persona_agent_profile_path if settings else None,
    )
    facts_path, facts_source = _resolve_kind(
        "facts",
        base,
        override=settings.persona_agent_facts_path if settings else None,
    )
    config_path, config_source = _resolve_kind(
        "config",
        base,
        override=settings.persona_agent_config_path if settings else None,
    )
    return ResolvedPersonaPack(
        profile_path=profile_path,
        facts_path=facts_path,
        config_path=config_path,
        sources={
            "profile": profile_source,
            "facts": facts_source,
            "config": config_source,
        },
    )


def load_yaml(path: Path) -> Any:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if data is not None else {}


def load_profile(path: Path) -> dict[str, Any]:
    data = load_yaml(path)
    if not isinstance(data, dict):
        raise TypeError(f"Expected mapping in profile file: {path}")
    return data


def load_facts(path: Path) -> list[dict[str, Any]]:
    data = load_yaml(path)
    if data == {}:
        return []
    if not isinstance(data, list):
        raise TypeError(f"Expected list in facts file: {path}")
    return data


def load_config(path: Path) -> dict[str, Any]:
    data = load_yaml(path)
    if not isinstance(data, dict):
        raise TypeError(f"Expected mapping in config file: {path}")
    return data
