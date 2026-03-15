from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class Visibility(str, Enum):
    PUBLIC = "public"
    PROTECTED = "protected"
    PRIVATE = "private"
    SEALED = "sealed"


class MemoryKind(str, Enum):
    FACT = "fact"
    PREFERENCE = "preference"
    STYLE = "style"
    DECISION = "decision"
    EPISODIC = "episodic"


class AgentMode(str, Enum):
    CHAT = "chat"
    REPLY = "reply"
    REWRITE = "rewrite"
    SIMULATE = "simulate"
    REFLECT = "reflect"
    MEMORY = "memory"


class FactRecord(BaseModel):
    id: str
    text: str
    tags: list[str] = Field(default_factory=list)
    visibility: Visibility
    confidence: float = 1.0
    source: str = "unknown"


class MemoryRecord(BaseModel):
    id: str
    kind: MemoryKind
    content: str
    visibility: Visibility
    confidence: float = 1.0
    importance: int = 1
    source: str = "conversation"
    created_at: str
    embedding: list[float] | None = None


class RetrievedItem(BaseModel):
    id: str
    text: str
    source_type: Literal["fact", "memory"]
    visibility: Visibility
    confidence: float
    importance: int = 1
    score: float


class AgentResponse(BaseModel):
    mode: AgentMode
    text: str
    retrieved_ids: list[str] = Field(default_factory=list)
    stored_memory_id: str | None = None


class MemoryCandidate(BaseModel):
    should_store: bool = False
    kind: MemoryKind = MemoryKind.EPISODIC
    content: str = ""
    visibility: Visibility = Visibility.PROTECTED
    confidence: float = 0.5
    importance: int = 1
    rationale: str = ""
