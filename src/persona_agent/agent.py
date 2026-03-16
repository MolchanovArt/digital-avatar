from __future__ import annotations

from openai import OpenAI

from .config import Settings, require_openai_api_key
from .memory import MemoryManager
from .persona_loader import load_profile, resolve_persona_pack
from .prompts import build_runtime_prompt
from .schemas import AgentMode, AgentResponse
from .storage import SQLiteStore


class PersonaAgent:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.persona_pack = resolve_persona_pack(settings)
        self.store = SQLiteStore(settings.persona_agent_db_path)
        self.memory = MemoryManager(settings, self.store)
        self._client: OpenAI | None = None

    @property
    def client(self) -> OpenAI:
        if self._client is None:
            api_key = require_openai_api_key(self.settings)
            self._client = OpenAI(api_key=api_key)
        return self._client

    def profile_summary(self) -> str:
        profile = load_profile(self.persona_pack.profile_path)
        name = profile.get("identity", {}).get("preferred_name", "Unknown persona")
        full_name = profile.get("identity", {}).get("full_name", name)
        description = profile.get("identity", {}).get("core_self_description", "No profile summary yet.")
        source = self.persona_pack.sources["profile"]
        return f"{name} / {full_name} — {description} [{source}]"

    def memory_search(self, query: str) -> str:
        items = self.memory.retrieve(query, AgentMode.MEMORY, top_k=8)
        if not items:
            return "No relevant memory found yet."
        return "\n".join(
            f"- [{item.source_type}|{item.visibility.value}|{item.confidence:.2f}] {item.text}" for item in items
        )

    def run(
        self,
        *,
        session_id: str,
        user_text: str,
        mode: AgentMode = AgentMode.CHAT,
    ) -> AgentResponse:
        profile = load_profile(self.persona_pack.profile_path)
        retrieved_items = self.memory.retrieve(user_text, mode, top_k=self.settings.persona_agent_top_k)
        recent_messages = self.store.get_recent_messages(
            session_id=session_id,
            limit=self.settings.persona_agent_max_recent_messages,
        )
        runtime_prompt = build_runtime_prompt(
            mode=mode,
            profile=profile,
            canonical_facts=[],
            retrieved_items=retrieved_items,
            recent_messages=recent_messages,
            user_text=user_text,
            persona_note=self.persona_pack.runtime_note(),
        )

        self.store.add_message(session_id, "user", user_text)

        response = self.client.responses.create(
            model=self.settings.openai_model,
            input=runtime_prompt,
            store=False,
        )
        text = response.output_text.strip()

        self.store.add_message(session_id, "assistant", text)

        stored_memory_id = None
        if self.settings.persona_agent_enable_memory_writes and mode in {AgentMode.CHAT, AgentMode.REFLECT}:
            candidate = self.memory.extract_memory_candidate(user_text, text)
            stored_memory_id = self.memory.maybe_store_candidate(candidate) if candidate else None

        return AgentResponse(
            mode=mode,
            text=text,
            retrieved_ids=[item.id for item in retrieved_items],
            stored_memory_id=stored_memory_id,
        )
