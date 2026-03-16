from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from openai import OpenAI

from .config import Settings, require_openai_api_key
from .persona_loader import load_facts, load_profile, resolve_persona_pack
from .policy import allow_visibility
from .prompts import build_runtime_prompt
from .schemas import AgentMode, FactRecord
from .storage import SQLiteStore


@dataclass(frozen=True)
class LocalRuntimeResult:
    mode: AgentMode
    text: str
    persona_note: str
    persona_sources: dict[str, str]


class LocalPersonaRuntime:
    def __init__(self, settings: Settings, *, root: Path | None = None):
        self.settings = settings
        self.persona_pack = resolve_persona_pack(settings, root=root)
        self.store = SQLiteStore(settings.persona_agent_db_path)
        self._client: OpenAI | None = None
        self._init_store()

    @property
    def client(self) -> OpenAI:
        if self._client is None:
            api_key = require_openai_api_key(self.settings)
            self._client = OpenAI(api_key=api_key)
        return self._client

    def _init_store(self) -> None:
        db_path = Path(self.settings.persona_agent_db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.store.init()

    def persona_source_summary(self) -> str:
        return ", ".join(f"{kind}={source}" for kind, source in self.persona_pack.sources.items())

    def persona_path_summary(self) -> str:
        return ", ".join(
            [
                f"profile={self.persona_pack.profile_path}",
                f"facts={self.persona_pack.facts_path}",
                f"config={self.persona_pack.config_path}",
            ]
        )

    def visible_facts(self, mode: AgentMode) -> list[FactRecord]:
        records = [FactRecord(**record) for record in load_facts(self.persona_pack.facts_path)]
        return [record for record in records if allow_visibility(mode, record.visibility)]

    def build_prompt(self, *, session_id: str, user_text: str, mode: AgentMode) -> str:
        profile = load_profile(self.persona_pack.profile_path)
        canonical_facts = self.visible_facts(mode)
        recent_messages = self.store.get_recent_messages(
            session_id=session_id,
            limit=self.settings.persona_agent_max_recent_messages,
        )
        return build_runtime_prompt(
            mode=mode,
            profile=profile,
            canonical_facts=canonical_facts,
            retrieved_items=[],
            recent_messages=recent_messages,
            user_text=user_text,
            persona_note=self.persona_pack.runtime_note(),
        )

    def run(self, *, session_id: str, user_text: str, mode: AgentMode) -> LocalRuntimeResult:
        client = self.client
        prompt = self.build_prompt(session_id=session_id, user_text=user_text, mode=mode)
        self.store.add_message(session_id, "user", user_text)

        response = client.responses.create(
            model=self.settings.openai_model,
            input=prompt,
            store=False,
        )
        text = response.output_text.strip()
        self.store.add_message(session_id, "assistant", text)

        return LocalRuntimeResult(
            mode=mode,
            text=text,
            persona_note=self.persona_pack.runtime_note(),
            persona_sources=dict(self.persona_pack.sources),
        )
