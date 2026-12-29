#!/usr/bin/env python3
"""
Agent Briefing Team — a four-agent pipeline that turns a topic into a
short research brief.

Pipeline (strictly in order):

    Researcher -> Writer -> Critic -> Editor

Each agent is nothing but a system prompt (see prompts/) plus the previous
agents' output. The Critic gates the Editor: the Editor only ever edits a
draft that arrives with findings attached.

Modes:
    --dry-run   No network. Each agent "responds" with the canned stub in
                stubs/, so the whole pipeline can be run and inspected
                offline. Stubs are samples, not live model output.
    (default)   Live mode. Calls any OpenAI-compatible chat-completions
                endpoint configured by environment variables:
                    LLM_BASE_URL   e.g. https://api.openai.com/v1
                    LLM_API_KEY    your key (read from env, never stored)
                    LLM_MODEL      e.g. gpt-4o-mini

Usage:
    python3 orchestrator.py --dry-run --topic "How small towns can use AI training programmes"
    LLM_BASE_URL=... LLM_API_KEY=... LLM_MODEL=... python3 orchestrator.py --topic "..."

Standard library only. No dependencies.
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AGENTS = ["researcher", "writer", "critic", "editor"]


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------

def load_prompt(agent: str) -> str:
    """Each agent's entire behaviour is its prompt file. Nothing is hidden
    in code: edit the markdown, and you have changed the agent."""
    return (ROOT / "prompts" / f"{agent}.md").read_text(encoding="utf-8")


def load_stub(agent: str) -> str:
    """Canned response used in --dry-run mode, clearly labelled on disk."""
    return (ROOT / "stubs" / f"{agent}.md").read_text(encoding="utf-8")


# --------------------------------------------------------------------------
# Model call (live mode only)
# --------------------------------------------------------------------------

def call_model(system_prompt: str, user_message: str) -> str:
    """One chat-completions call to an OpenAI-compatible endpoint.

    Configuration comes from the environment so no key ever touches disk.
    Fails loudly with a plain message: a pipeline that hides its errors
    produces briefs nobody should trust.
    """
    base_url = os.environ.get("LLM_BASE_URL", "").rstrip("/")
    api_key = os.environ.get("LLM_API_KEY", "")
    model = os.environ.get("LLM_MODEL", "")
    if not base_url or not model:
        raise SystemExit(
            "Live mode needs LLM_BASE_URL and LLM_MODEL environment "
            "variables (and LLM_API_KEY if your endpoint requires one). "
            "Or run with --dry-run to see the pipeline with stubbed "
            "responses."
        )

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "temperature": 0.4,
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    request = urllib.request.Request(
        base_url + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise SystemExit(f"Model call failed: {exc}")
    return data["choices"][0]["message"]["content"]


def run_agent(agent: str, user_message: str, dry_run: bool) -> str:
    """Run one agent: its prompt file + the composed input for this stage.
    In dry-run mode the 'model' is the stub file, so the run is fully
    reproducible offline."""
    if dry_run:
        return load_stub(agent)
    return call_model(load_prompt(agent), user_message)


# --------------------------------------------------------------------------
# Pipeline
# --------------------------------------------------------------------------

def stage_banner(stage_no: int, agent: str) -> None:
    print(f"\n{'=' * 70}")
    print(f"STAGE {stage_no}/4 — {agent.upper()}")
    print("=" * 70)


def run_pipeline(topic: str, dry_run: bool) -> str:
    """Run all four stages in order and return the Editor's final brief.

    Each stage's input is written out explicitly below — the hand-offs are
    the design. The Critic receives the notes as well as the draft, because
    a critique that cannot check claims against the research is opinion.
    The Editor receives the draft and the findings, because an edit with
    no findings is just a second draft.
    """
    mode = "DRY RUN (stubbed model responses)" if dry_run else "LIVE"
    print(f"Agent Briefing Team — mode: {mode}")
    print(f"Topic: {topic}")

    # Stage 1 — Researcher: topic in, questions + notes out.
    stage_banner(1, "researcher")
    notes = run_agent("researcher", f"Topic: {topic}", dry_run)
    print(notes)

    # Stage 2 — Writer: topic + notes in, draft brief out.
    stage_banner(2, "writer")
    draft = run_agent(
        "writer",
        f"Topic: {topic}\n\n--- RESEARCHER'S OUTPUT ---\n{notes}",
        dry_run,
    )
    print(draft)

    # Stage 3 — Critic: topic + notes + draft in, findings out.
    stage_banner(3, "critic")
    findings = run_agent(
        "critic",
        f"Topic: {topic}\n\n--- RESEARCHER'S OUTPUT ---\n{notes}"
        f"\n\n--- WRITER'S DRAFT ---\n{draft}",
        dry_run,
    )
    print(findings)

    # Stage 4 — Editor: topic + draft + findings in, final brief out.
    stage_banner(4, "editor")
    final = run_agent(
        "editor",
        f"Topic: {topic}\n\n--- WRITER'S DRAFT ---\n{draft}"
        f"\n\n--- CRITIC'S FINDINGS ---\n{findings}",
        dry_run,
    )
    print(final)

    return final


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Turn a topic into a short research brief with a "
                    "four-agent pipeline (Researcher, Writer, Critic, Editor)."
    )
    parser.add_argument("--topic", required=True, help="The brief's topic.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Use the canned responses in stubs/ instead of calling a model.",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="Also write the final brief to this file (e.g. brief.md).",
    )
    args = parser.parse_args()

    final_brief = run_pipeline(args.topic, args.dry_run)

    if args.out:
        Path(args.out).write_text(final_brief + "\n", encoding="utf-8")
        print(f"\nFinal brief written to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
