from __future__ import annotations

import json
from pathlib import Path

import yaml
from openai import OpenAI

from .config import Settings, require_openai_api_key
from .policy import allow_visibility
from .schemas import (
    AgentMode,
    FactRecord,
    MemoryCandidate,
    MemoryKind,
    MemoryRecord,
    RetrievedItem,
    Visibility,
)
from .storage import SQLiteStore
from .utils import cosine_similarity, make_id, now_iso, safe_json_loads


class MemoryManager:
    def __init__(self, settings: Settings, store: SQLiteStore):
        self.settings = settings
        self.store = store
        self._client: OpenAI | None = None

    @property
    def client(self) -> OpenAI:
        if self._client is None:
            api_key = require_openai_api_key(self.settings, command_hint="python scripts/bootstrap.py")
            self._client = OpenAI(api_key=api_key)
        return self._client

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        response = self.client.embeddings.create(
            model=self.settings.openai_embedding_model,
            input=texts,
        )
        return [item.embedding for item in response.data]

    def seed_facts_from_yaml(self, path: str) -> None:
        records = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or []
        facts = [FactRecord(**record) for record in records]
        embeddings = self.embed_texts([fact.text for fact in facts])
        for fact, emb in zip(facts, embeddings):
            self.store.upsert_fact(fact, emb)

    def retrieve(self, query: str, mode: AgentMode, top_k: int | None = None) -> list[RetrievedItem]:
        top_k = top_k or self.settings.persona_agent_top_k
        query_embedding = self.embed_texts([query])[0]
        results: list[RetrievedItem] = []

        for row in self.store.all_facts():
            visibility = Visibility(row["visibility"])
            if not allow_visibility(mode, visibility):
                continue
            emb = json.loads(row["embedding_json"]) if row["embedding_json"] else None
            score = cosine_similarity(query_embedding, emb) if emb else 0.0
            score += 0.10 * float(row["confidence"])
            results.append(
                RetrievedItem(
                    id=row["id"],
                    text=row["text"],
                    source_type="fact",
                    visibility=visibility,
                    confidence=float(row["confidence"]),
                    importance=1,
                    score=score,
                )
            )

        for row in self.store.all_memories():
            visibility = Visibility(row["visibility"])
            if not allow_visibility(mode, visibility):
                continue
            emb = json.loads(row["embedding_json"]) if row["embedding_json"] else None
            score = cosine_similarity(query_embedding, emb) if emb else 0.0
            score += 0.15 * float(row["confidence"])
            score += 0.02 * int(row["importance"])
            results.append(
                RetrievedItem(
                    id=row["id"],
                    text=row["content"],
                    source_type="memory",
                    visibility=visibility,
                    confidence=float(row["confidence"]),
                    importance=int(row["importance"]),
                    score=score,
                )
            )

        results.sort(key=lambda item: item.score, reverse=True)
        return results[:top_k]

    def extract_memory_candidate(self, user_text: str, assistant_text: str) -> MemoryCandidate | None:
        prompt = f"""
You are extracting durable memory for a persona agent.

Decide whether the following interaction contains a durable memory worth storing.
Store only if it adds one of:
- stable fact
- preference
- style rule
- decision rule
- notable project context
- recurring behavior

Return strict JSON with keys:
should_store, kind, content, visibility, confidence, importance, rationale

Allowed kind values:
fact, preference, style, decision, episodic

Allowed visibility values:
public, protected, private, sealed

Interaction:
[USER]
{user_text}

[ASSISTANT]
{assistant_text}
"""
        response = self.client.responses.create(
            model=self.settings.openai_fast_model,
            input=prompt,
            store=False,
        )
        try:
            data = safe_json_loads(response.output_text)
            return MemoryCandidate(**data)
        except Exception:
            return None

    def maybe_store_candidate(self, candidate: MemoryCandidate) -> str | None:
        if not candidate or not candidate.should_store or not candidate.content.strip():
            return None
        embedding = self.embed_texts([candidate.content])[0]
        memory = MemoryRecord(
            id=make_id("mem"),
            kind=MemoryKind(candidate.kind),
            content=candidate.content.strip(),
            visibility=Visibility(candidate.visibility),
            confidence=float(candidate.confidence),
            importance=int(candidate.importance),
            source="conversation",
            created_at=now_iso(),
            embedding=embedding,
        )
        self.store.insert_memory(memory)
        return memory.id
