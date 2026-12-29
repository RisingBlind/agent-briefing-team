# Agent Briefing Team

A four-agent pipeline that turns a topic into a short, honest research
brief. Each agent is a single system prompt — the prompts are the product —
and a small Python orchestrator runs them in order.

**Designed and built by Son Kim, by directing AI.** This is a portfolio
demonstration: a small system built fresh to show how I design
multi-agent work — the expected result defined before anything runs,
each agent's behaviour specified in writing, and a critic gate between
drafting and publishing. It contains no proprietary code.

## The team

| Agent | Job | Prompt |
|---|---|---|
| **Researcher** | Breaks the topic into questions; writes notes it can stand behind; marks anything that would need a source | [prompts/researcher.md](prompts/researcher.md) |
| **Writer** | Drafts a 400–600 word brief from the notes only, carrying the notes' honesty about gaps into the text | [prompts/writer.md](prompts/writer.md) |
| **Critic** | Checks the draft against the notes and a four-point rubric (unsupported claims, gaps, tone, shape); issues findings, never rewrites | [prompts/critic.md](prompts/critic.md) |
| **Editor** | Applies the Critic's findings and produces the final brief; may not add new material | [prompts/editor.md](prompts/editor.md) |

## Run it

Dry run — no network, no key, fully reproducible. Each agent responds
with the canned stub in `stubs/`, so you can watch the whole pipeline
work end to end:

```bash
python3 orchestrator.py --dry-run \
  --topic "How small towns can use AI training programmes" \
  --out brief.md
```

Live run — against any OpenAI-compatible chat endpoint, configured by
environment variables (the key is read from the environment and never
written to disk):

```bash
export LLM_BASE_URL="https://api.openai.com/v1"   # or any compatible endpoint
export LLM_API_KEY="..."                          # your key
export LLM_MODEL="gpt-4o-mini"                    # or your endpoint's model
python3 orchestrator.py --topic "Your topic here" --out brief.md
```

Standard library only. No dependencies, nothing to install.

## Sample output

[`sample-output/`](sample-output/) holds a real captured dry run on the
topic *"How small towns can use AI training programmes"*: the full run
log, stage by stage, and the final brief. It is labelled as what it is —
**a dry run with stubbed model responses**, included so the pipeline's
behaviour can be inspected without an API key. Watch what the Critic
catches in the Writer's draft (two invented statistics) and what the
Editor does about it. That gate is the point of the design.

## Design decisions

- **Prompts are separate files, not strings in code.** An agent's
  behaviour should be readable, reviewable, and changeable by editing one
  markdown document — the same way you'd hand a person a written brief.
  The orchestrator contains no agent behaviour at all.
- **The Critic gates the Editor.** The Editor never receives an
  uncritiqued draft, and the Critic never edits. Checking and fixing are
  different jobs; an agent that grades its own homework grades it
  generously. The Critic checks claims against the Researcher's notes —
  not against its own knowledge — so the standard is the record, not an
  opinion.
- **Output contracts are exact.** Every prompt specifies its output
  structure precisely, so the next stage (and a human reader) can rely on
  the shape. Vague output formats are where pipelines quietly break.
- **Failure behaviour is written down.** Each prompt says what to do when
  its input is insufficient — flag it, narrow the claim, or stop — rather
  than improvising. An agent that cannot say "not established" will
  eventually invent something.
- **One file, no framework.** The orchestration is deliberately a single
  readable Python file. The interesting part of this system is the prompt
  design, and nothing should stand between a reader and it.

## Licence

MIT — see [LICENSE](LICENSE). This demo only; it covers this repository's
code and prompts, nothing else.
