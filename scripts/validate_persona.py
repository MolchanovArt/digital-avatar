from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from persona_agent.persona_loader import repo_root

SCHEMA_MAP = {
    "profile.yaml": "schemas/profile.schema.json",
    "facts.yaml": "schemas/facts.schema.json",
    "config.yaml": "schemas/config.schema.json",
}


def load_yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def validate_file(schema_path: Path, data_path: Path) -> list[str]:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    errors = []
    for error in sorted(validator.iter_errors(load_yaml(data_path)), key=str):
        location = ".".join(str(part) for part in error.absolute_path) or "<root>"
        errors.append(f"{data_path}: {location}: {error.message}")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a persona pack against the starter schemas.")
    parser.add_argument(
        "--persona-dir",
        default="persona/private",
        help="Directory containing profile.yaml, facts.yaml, and config.yaml.",
    )
    args = parser.parse_args()

    root = repo_root()
    persona_dir = root / args.persona_dir
    if not persona_dir.exists():
        print(f"Persona directory does not exist: {persona_dir}")
        sys.exit(1)

    errors: list[str] = []
    for data_name, schema_name in SCHEMA_MAP.items():
        data_path = persona_dir / data_name
        schema_path = root / schema_name
        if not data_path.exists():
            errors.append(f"Missing required persona file: {data_path}")
            continue
        errors.extend(validate_file(schema_path, data_path))

    if errors:
        for error in errors:
            print(error)
        sys.exit(1)

    print(f"Persona pack is valid: {persona_dir}")


if __name__ == "__main__":
    main()
