from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from persona_agent.persona_loader import repo_root

TEMPLATE_FILES = {
    "data/templates/profile.template.yaml": "persona/private/profile.yaml",
    "data/templates/facts.template.yaml": "persona/private/facts.yaml",
    "data/templates/config.template.yaml": "persona/private/config.yaml",
}


def copy_if_needed(source: Path, destination: Path, *, force: bool) -> str:
    if destination.exists() and not force:
        return f"skipped {destination}"
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)
    return f"wrote {destination}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize a private persona pack from templates.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing private persona files.")
    args = parser.parse_args()

    root = repo_root()
    results = []
    for source_text, destination_text in TEMPLATE_FILES.items():
        results.append(
            copy_if_needed(
                root / source_text,
                root / destination_text,
                force=args.force,
            )
        )

    (root / "memory/private").mkdir(parents=True, exist_ok=True)

    for line in results:
        print(line)

    print("\nNext steps:")
    print("1. Edit persona/private/profile.yaml, facts.yaml, and config.yaml.")
    print("2. Run: python scripts/validate_persona.py")
    print('3. Smoke test locally: python -m persona_agent chat --message "Hello"')
    print("4. Optional: run python scripts/bootstrap.py for retrieval and memory features")


if __name__ == "__main__":
    main()
