from __future__ import annotations

from pathlib import Path

from persona_agent.config import MissingOpenAIAPIKeyError, get_settings, require_openai_api_key
from persona_agent.memory import MemoryManager
from persona_agent.persona_loader import resolve_persona_pack
from persona_agent.storage import SQLiteStore


def main() -> None:
    settings = get_settings()
    try:
        require_openai_api_key(settings, command_hint="python scripts/bootstrap.py")
    except MissingOpenAIAPIKeyError as exc:
        print(exc)
        raise SystemExit(1) from exc
    persona_pack = resolve_persona_pack(settings)

    db_path = Path(settings.persona_agent_db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    store = SQLiteStore(str(db_path))
    store.init()

    memory = MemoryManager(settings, store)
    memory.seed_facts_from_yaml(str(persona_pack.facts_path))

    print(f"Initialized DB at {db_path}")
    print(f"Seeded canonical facts from {persona_pack.facts_path}")
    print(persona_pack.runtime_note())


if __name__ == "__main__":
    main()
