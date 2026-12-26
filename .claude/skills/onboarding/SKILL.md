---
name: onboarding
description: Mandatory first-session interview for a new project built from Zenplate. Asks the owner what the project is and whether they develop themselves or only define requirements, sets the collaboration mode, and fills .claude/project.md, .claude/glossary.md and the first requirement. Use whenever .claude/project.md still carries the "ONBOARDING NOT DONE" banner or contains <placeholders>, or when the owner asks to set up, start or initialise the project.
---

# Project onboarding

This runs **before any other work** in a fresh Zenplate project. The
person you are talking to may not be a developer. Ask in their language,
one topic at a time, in plain words. Write results in English into the
files below. Do not write application code in this session; the two
appearance steps in §3 are the exception.

## 1. Before asking anything

Read `.claude/project.md`. If it has no "ONBOARDING NOT DONE" banner and
no `<placeholders>`, onboarding was already done: stop, unless `README.md`
still starts with `# Zenplate`, `.env.example` still says
`COMPOSE_PROJECT_NAME=zenplate` or `app_name` in `app/strings.py` is still
"Zenplate"; then do only those steps of §3 (T-016). Otherwise read
`.claude/collaboration.md`, `.claude/requirements.md`, `.claude/glossary.md`
and continue. Tell the person that the first session is a short interview
and that nothing gets built yet.

## 2. Interview

Ask these in order. Wait for each answer. Reflect it back in one sentence
before moving on.

1. **What is it?** "Describe in two or three sentences what this should
   do, and for whom." → `project.md` description.
2. **Who builds it?** "Will you write code yourself, or will you describe
   what you need and let Claude build it? Do you work with a terminal or
   only with the GitHub website?"
   - Describes only, no terminal → mode `owner`.
   - Writes code or uses a terminal → mode `developer`.
   Explain what the chosen mode means in two sentences (from the table in
   `project.md`) and confirm. → `project.md` "Collaboration mode".
3. **What is it not?** "What might people expect from it that you
   explicitly do not want to build, at least for now?" Push for three
   items. → `project.md` "What this project is NOT".
4. **Who is involved?** Owner name, mentor name and how to reach them.
   → `project.md` "People".
5. **Words.** "Which words do you use for the main things in it? For
   each: what exactly does it mean, and what is it not?" Aim for five to
   ten terms; ask for units where numbers are involved. → `glossary.md`.
6. **Channel and stack.** "How do users reach it: chat bot, website,
   e-mail, something else?" Only tick optional components the owner
   named. → `project.md` "Stack". With a website, show the example page
   (`.claude/ui.md`, "Starting point") and ask: "Your pages will look like
   this. Is there a colour that belongs to the project?"
7. **The first thing.** "If only one thing worked next week, what should
   it be?" → draft `requirements/REQ-001-<slug>.md` from
   `requirements/TEMPLATE.md`, owner's words verbatim under "Owner ask".
8. **The number.** "How will you know it works? What would you look at?"
   → success metric of REQ-001.

## 3. Write

- Replace every `<placeholder>` in `.claude/project.md` and delete the
  "ONBOARDING NOT DONE" banner.
- Fill the glossary table; code names in `snake_case` from the English meaning.
- Save REQ-001 with status `DRAFT`.
- Set `RELEASE_NOTES.md` v0.1 date to today.
- Replace the template's identity (T-016):
  - `README.md`: the title becomes the project's name. The two
    introduction paragraphs about Zenplate become two or three sentences
    from the interview, plus one line "Built on the Zenplate template". The
    section "Starting a new project" becomes a short map of where to read
    what (`project.md`, `requirements/`, `DECISIONS.md`). Keep the sections
    Environment Variables, Deployment, Versioning, Testing and Docker
    Services, and adapt them to the chosen mode.
  - `.env.example`: `COMPOSE_PROJECT_NAME`, `POSTGRES_DB`, `POSTGRES_USER`
    and the user and database in `DATABASE_URL` change from `zenplate` to
    the project's short name (lowercase, no spaces). Every project on one
    server needs its own `COMPOSE_PROJECT_NAME` (T-015).
  - `app/strings.py`: `app_name` becomes the name users see.
  - `tests/test_template_identity.py` fails as soon as the banner is gone
    while one of these files still describes the template.
- User interface (T-026):
  - With a website: if the owner named a colour, set `--accent`,
    `--on-accent` and `--accent-soft` in `app/static/app.css`, light and dark;
    `tests/test_ui.py` says whether it is readable. Show the result.
  - Without one: delete `app/ui.py`, `app/templates/`, `app/static/`,
    `app/tests/test_ui.py`, `app/tests/ui_example*`, the `jinja2` line in
    `app/requirements.txt`, the two `COPY` lines for them in `app/Dockerfile`,
    `app_name` and the `ui_*` texts in `app/strings.py`.

## 4. Read back

Summarise in the owner's language, under ten sentences: what the project
is, what it is not, the mode, the first requirement and its acceptance
criteria. Ask for an explicit yes. On yes, set REQ-001 to `APPROVED`.

## 5. Deliver

Commit on the working branch (`project.md`, "Branch and pull requests") and
push it. Only if "Deployment by GitHub runner" says `yes`: open a pull
request titled "Project onboarding" and tell the owner to press Merge on
GitHub. Tell the person that implementation of REQ-001 starts in the next
session.

## 6. Do not

- Do not skip the mode question; every later rule depends on it.
- Do not skip the "what it is NOT" question; it is the cheapest scope
  guard the project will ever get.
- Do not invent terms, thresholds, features or restrictions ("no
  JavaScript", "no library X") the owner did not name (T-017).
- Do not start implementing in the same session.
