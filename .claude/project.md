# Project Configuration

> **ONBOARDING NOT DONE.** This file still contains `<placeholders>`.
> Before doing ANY other work in this repository, run the `onboarding`
> skill (`.claude/skills/onboarding/SKILL.md`): it asks the owner what the
> project is and which collaboration mode applies, and fills this file.
> Remove this banner when onboarding is complete.

**<PROJECT_NAME>** is a <one-sentence description in the owner's words>.

**Project Path:** `/path/to/project`

## Collaboration mode

**Mode:** `<owner | developer>`

**Deployment by GitHub runner:** `no` (the mentor sets `yes` in `SETUP.md` §4)

| Mode | Who develops | How a change is released | Rules |
|------|--------------|--------------------------|-------|
| `owner` | Claude. The owner defines requirements and never uses a terminal. | With a runner: Claude opens a pull request, the owner merges it on GitHub, the server tests and deploys. Without: Claude pushes, the mentor releases with `./merge-to-main.sh` and `./redeploy.sh`. | `collaboration.md` and `requirements.md` are binding |
| `developer` | A developer, with Claude. | `./merge-to-main.sh` / `./redeploy.sh` in a terminal; with a runner also by PR merge on GitHub. | `collaboration.md` §2 and §6 are recommendations |

## Branch and pull requests

Binding in both modes (T-018). The rule is `CLAUDE.md` Rule 2.

- **The working branch is `claude/work`.**
  ```bash
  git fetch origin
  git switch claude/work || git switch -c claude/work --no-track origin/main
  git merge origin/main --no-edit
  ```
  Merge `origin/claude/work` as well if it is ahead.
- **A pull request only with a runner.** Claude opens one only if "Deployment
  by GitHub runner" above says `yes`. `deploy.yml` proves nothing: it ships
  with the template.
- **Otherwise the push is the end.** No pull request, and no word about it:
  do not announce that none was opened, do not offer one, do not ask.

## What this project is NOT

Scope creep is the most common way a small project drifts. List what is
explicitly out of scope, so a request that lands here is escalated instead
of built:

- NOT a <e.g. "general chat bot">
- NOT a <e.g. "multi-tenant SaaS">
- NOT a <e.g. "replacement for the owner's accounting tool">

## People

| Role | Who | Responsibility |
|------|-----|----------------|
| **Owner** | <name> | Defines what the product does. With a runner: merges pull requests on GitHub. |
| **Mentor** | <name> | Reviews architecture and decisions, runs the server. Reachable via <channel>. |
| **Claude** | — | Implements. Follows `CLAUDE.md`, this directory and `DECISIONS.md`. |

## Stack

- **Language**: Python 3.12
- **Database**: PostgreSQL 16 (SQLAlchemy 2.x, numbered migrations)
- **Web** (optional): FastAPI + Jinja2
- **LLM** (optional): see `.claude/llm.md`
- **Deployment**: Docker Compose on one server; GitHub Actions self-hosted runner runs `./redeploy.sh`
- **Tests**: pytest (+ ruff via `pytest --ruff`)

## Quick Reference

```
VERSION                 # App version (MAJOR.MINOR), source of truth
DECISIONS.md            # Architecture Decision Log of THIS project (ALWAYS maintain!)
RELEASE_NOTES.md        # User-facing change log (DE + EN)
Roadmap.md              # Scoped-but-not-scheduled ideas
README.md               # Operations, deployment, setup
requirements/           # One file per approved requirement (REQ-NNN-<slug>.md)
app/                    # Main code
├── main.py            # Application entrypoint (calls migrate_schema())
├── database.py        # SQLAlchemy models + MIGRATIONS runner
├── healthcheck.py     # Docker health probe (DB reachable?)
├── utils.py           # Timezone, datetime, logging helpers
├── strings.py         # i18n (DE/EN)
├── ui.py              # Renders the pages (if the project has a UI)
├── templates/         # Page frame and building blocks
├── static/            # Stylesheet and script: the look of every page
├── tests/             # pytest tests, example pages (ui_example*)
└── Dockerfile         # Container definition (COPY *.py, no per-file lines)
scripts/db-backup.sh    # pg_dump + retention, started by an Ofelia job (labels on db)
```

## Where to read what

| Question | File |
|----------|------|
| How do I turn an owner request into work? | `.claude/requirements.md` |
| How do I talk to the owner, what do I ask before doing? | `.claude/collaboration.md` |
| Which mistakes are ruled out for good, and how does a new one get on the list? | `.claude/error-classes.md`, `CLAUDE.md` Rule 15 |
| Where does new code go, what must never be mixed? | `.claude/architecture.md` |
| What does the owner call things, what does the code call them? | `.claude/glossary.md` |
| Why is the template built this way? | `.claude/template-decisions.md` |
| DB schema, migrations | `.claude/database.md` |
| Session handling, i18n, dates, logging | `.claude/code-patterns.md` |
| Tests | `.claude/testing.md` |
| Docker, deploy pipeline, backups, scheduled jobs, network posture | `.claude/deployment.md` |
| Several app instances, HAProxy, rolling deploy (only when needed) | `.claude/scaling.md` |
| Day-to-day operation (owner on GitHub, mentor in the terminal) | `.claude/operations.md` |
| Anything a person looks at: pages, tabs, tables, forms | `.claude/ui.md` |
| HTTP API conventions | `.claude/api-design.md` |
| LLM integration | `.claude/llm.md` |
| Classic ML training | `.claude/machine-learning.md` |
| Release notes | `.claude/release-notes.md` |
| Before finishing any task | `.claude/checklist.md` |
