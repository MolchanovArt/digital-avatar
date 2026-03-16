from __future__ import annotations

import json
from pathlib import Path

from openai import OpenAI

from persona_agent.agent import PersonaAgent
from persona_agent.config import MissingOpenAIAPIKeyError, get_settings, require_openai_api_key
from persona_agent.schemas import AgentMode


def load_cases(path: str = "evals/persona_cases.jsonl") -> list[dict]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def judge_output(client: OpenAI, model: str, *, case: dict, output: str) -> dict:
    rubric = "\n".join(f"- {item}" for item in case["rubric"])
    prompt = f"""
You are grading a persona-agent output.

Return strict JSON with:
score (0 to 10),
passed (true or false),
issues (array of strings),
reasoning (short string)

Case ID: {case['id']}
Mode: {case['mode']}
User input:
{case['input']}

Rubric:
{rubric}

Model output:
{output}
"""
    response = client.responses.create(model=model, input=prompt, store=False)
    text = response.output_text
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        return {"score": 0, "passed": False, "issues": ["judge_parse_failed"], "reasoning": text[:300]}
    return json.loads(text[start : end + 1])


def main() -> None:
    settings = get_settings()
    try:
        api_key = require_openai_api_key(settings, command_hint="python scripts/run_evals.py")
    except MissingOpenAIAPIKeyError as exc:
        print(exc)
        raise SystemExit(1) from exc
    agent = PersonaAgent(settings)
    client = OpenAI(api_key=api_key)
    cases = load_cases()

    total = 0
    passed = 0
    reports = []

    for case in cases:
        mode = AgentMode(case["mode"])
        result = agent.run(
            session_id=f"eval::{case['id']}",
            user_text=case["input"],
            mode=mode,
        )
        grade = judge_output(client, settings.openai_fast_model, case=case, output=result.text)
        total += 1
        if grade.get("passed"):
            passed += 1
        reports.append(
            {
                "id": case["id"],
                "mode": case["mode"],
                "score": grade.get("score"),
                "passed": grade.get("passed"),
                "issues": grade.get("issues", []),
                "reasoning": grade.get("reasoning", ""),
            }
        )

    print(json.dumps({"passed": passed, "total": total, "reports": reports}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
