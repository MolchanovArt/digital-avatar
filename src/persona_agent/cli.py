from __future__ import annotations

import argparse
import sys
from typing import Sequence

from .config import MissingOpenAIAPIKeyError, get_settings
from .runtime import LocalPersonaRuntime
from .schemas import AgentMode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local CLI for the privacy-safe persona agent starter.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    chat_parser = subparsers.add_parser("chat", help="Run one local chat turn.")
    chat_parser.add_argument("--message", required=True, help="User message to send to the persona runtime.")
    chat_parser.add_argument("--session-id", default="local-cli", help="Session identifier for recent message context.")

    rewrite_parser = subparsers.add_parser("rewrite", help="Rewrite text in the persona's style.")
    rewrite_parser.add_argument("--text", required=True, help="Text to rewrite in the persona's style.")
    rewrite_parser.add_argument(
        "--session-id",
        default="local-cli-rewrite",
        help="Session identifier for recent message context.",
    )

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    settings = get_settings()
    runtime = LocalPersonaRuntime(settings)

    try:
        if args.command == "chat":
            result = runtime.run(
                session_id=args.session_id,
                user_text=args.message,
                mode=AgentMode.CHAT,
            )
        else:
            result = runtime.run(
                session_id=args.session_id,
                user_text=args.text,
                mode=AgentMode.REWRITE,
            )
    except MissingOpenAIAPIKeyError as exc:
        print(exc, file=sys.stderr)
        return 2

    print(f"Persona source: {runtime.persona_source_summary()}")
    print(f"Persona files: {runtime.persona_path_summary()}")
    print(f"Runtime note: {result.persona_note}")
    print()
    print(result.text)
    return 0
