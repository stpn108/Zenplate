# Template Decisions (inherited from Zenplate)

These decisions are baked into the template. They explain why the
scaffolding looks the way it does and are **FINAL** for every project built
from Zenplate. They are not part of the project's own `DECISIONS.md`, which
starts empty at D-001. To deviate from one of them, add a project decision
that supersedes it and involve the mentor.

### T-001: Dockerfile copies `*.py`, tests excluded via `.dockerignore`

| | |
|---|---|
| **Decision** | `app/Dockerfile` uses `COPY *.py .`; `app/.dockerignore` excludes tests, caches and tooling. Non-Python assets still get explicit `COPY` lines. `tests/test_imports.py` imports every top-level module. |
| **In plain words** | A new code file can no longer be forgotten in the container build, which used to crash the app only after deployment. |
| **Reasoning** | ZenTallyBot D-029: every forgotten `COPY` produced a runtime ImportError in production. A template for non-technical owners must remove error classes rather than add checklist items. `CLAUDE.md` Rule 11 is satisfied automatically by the glob. |
| **Rejected alternatives** | (A) Per-file COPY lines plus a checklist item — the error class stays; (B) `COPY . .` — ships tests and tooling into the image |

### T-002: Numbered migrations with `schema_migrations` tracking and advisory lock, no Alembic

| | |
|---|---|
| **Decision** | `database.migrate_schema()` takes a Postgres advisory lock, runs `create_all()`, then applies every `(version, func)` in `MIGRATIONS` not yet recorded in `schema_migrations`, in one transaction. Migrations are append-only, idempotent and never `commit()`. SQLite runs the same path without the lock. |
| **In plain words** | Database changes are applied exactly once, in order, and a failed change is undone completely. Several app copies can start at once without breaking each other. |
| **Reasoning** | ZenTallyBot D-031 and D-110. Forbidding `commit()` inside migrations removes the need for a non-committing connection proxy. |
| **Rejected alternatives** | (A) Alembic — autogenerate drift, a second CLI and config surface; (B) inline `ALTER … IF NOT EXISTS` without tracking — no record, no rollback |

### T-003: Database backups as a Compose service running `pg_dump` in a loop (superseded by T-015)

| | |
|---|---|
| **Decision** | Service `db-backup` runs `scripts/db-backup.sh` every `BACKUP_INTERVAL` (default 4h) into `./volumes/backups`, pruning after `BACKUP_RETENTION_DAYS` (default 7). |
| **In plain words** | The database is saved automatically every few hours, so a mistake can be undone by going back to an earlier copy. |
| **Reasoning** | ZenTallyBot depends on an ofelia daemon shared with another project on the host; invisible in the repo. A loop inside Compose has no external dependency and shows up in `docker compose ps`. |
| **Rejected alternatives** | (A) ofelia labels — needs a daemon outside this repo; (B) host cron — invisible, lost on server rebuild |

### T-004: Container health = database reachable; deploy verifies the running commit

| | |
|---|---|
| **Decision** | `app` has a Docker healthcheck running `python healthcheck.py` (`SELECT 1`). `redeploy.sh` waits for `healthy` and verifies the running `GIT_COMMIT` equals the built one; either failing aborts with exit 1. |
| **In plain words** | After every deployment the script checks that the new version is actually running and can talk to the database. |
| **Reasoning** | `CLAUDE.md` Rule 11 requires health checks. ZenTallyBot D-156: a service ran a stale image for weeks because the check only warned. A DB probe works for any app type. |
| **Rejected alternatives** | (A) HTTP `/health` — only for web apps; (B) `pgrep` — proves a process exists, not that it works; (C) warning instead of failure |

### T-005: Written, approved requirement before code (owner mode)

| | |
|---|---|
| **Decision** | In `owner` mode every behaviour change starts as `requirements/REQ-NNN-<slug>.md`, drafted by Claude, read back in plain language, set to `APPROVED` by the owner before implementation. Acceptance criteria map 1:1 to tests. In `developer` mode the requirement file is recommended, not required. |
| **In plain words** | Nothing gets built until it is written down in a way the owner has read and confirmed. |
| **Reasoning** | A non-developer owner cannot compare "what was meant" with "what was built" in code. The written requirement is the only place where that comparison is possible. |
| **Rejected alternatives** | (A) GitHub issues — outside the repo, not versioned with the code; (B) one `REQUIREMENTS.md` — unbounded, no per-feature status; (C) no gate |

### T-006: Repository content in English, conversation in the owner's language

| | |
|---|---|
| **Decision** | Files are English (`CLAUDE.md` Rule 1); the verbatim "Owner ask" keeps the owner's language; Claude talks to the owner in their language; `RELEASE_NOTES.md` is DE + EN; every decision has an "In plain words" row. |
| **In plain words** | Project files are in English so they stay consistent; talking to you happens in your language. |
| **Reasoning** | Rule 1 is immutable. ZenTallyBot's log became bilingual over time; a plain-words row avoids a second document. |
| **Rejected alternatives** | (A) owner-language files — violates Rule 1; (B) two versions of each file — drift |

### T-007: Release = merge a pull request on GitHub; the server tests and deploys automatically (amended by T-018)

| | |
|---|---|
| **Decision** | Claude opens a pull request for every change. `ci.yml` shows tests green or red on the PR. The owner merges on GitHub. On `main`, `version-bump.yml` bumps `VERSION`; when it completes, `deploy.yml` runs on a self-hosted runner on the server: `git pull` in `DEPLOY_DIR`, then `./redeploy.sh` (tests in the real test container, deploy only on green, verify health and commit). Deploy starts on completion of the bump run regardless of its outcome, and the bump treats a rejected push as a warning, so a version number can never block a deploy. Branch rules on `main` block force pushes and deletions only; a required check or PR requirement would only stop the version number from advancing. The gate is the server-side test run, not the Merge button. One runner per repository (personal accounts have no org runners); that is also what isolates several projects on one server. In `developer` mode `./merge-to-main.sh` and `./redeploy.sh` remain available as a terminal path. |
| **In plain words** | You release by clicking "Merge" on GitHub. The server then tests the new version itself and only switches over if every test passes. You never need a terminal. |
| **Reasoning** | The owner must not need a console. GitHub is the one interface they have: PR, checks, merge button, Actions log. ZenTallyBot's webhook receiver (D-039/D-041) was deprecated: custom HTTP server, systemd, token auth, lock. A self-hosted runner is outbound-only, needs no secrets in the repo, and reuses `redeploy.sh` so manual and automatic deploys are identical. Triggering on completion of the bump workflow gives exactly one deploy per merge with the final `VERSION`. |
| **Rejected alternatives** | (A) webhook receiver — the deprecated design; (B) SSH from GitHub-hosted runners — private key in secrets, inbound SSH; (C) cron `git pull` on the server — no visibility for the owner; (D) tests only on GitHub-hosted runners — not on the server; (E) owner runs scripts in a terminal — the requirement this template exists to remove |

### T-008: Release notes as `RELEASE_NOTES.md` (Markdown, DE + EN)

| | |
|---|---|
| **Decision** | User-facing changes go to `RELEASE_NOTES.md` in the repo root, newest first, one DE and one EN bullet per change, grouped by `VERSION`. |
| **In plain words** | One file lists, in everyday language, what changed for users in each version. |
| **Reasoning** | The checklist demanded release notes but no file existed. Markdown is readable on GitHub without tooling. |
| **Rejected alternatives** | (A) JSON like ZenTallyBot — needs an in-app renderer; (B) git releases — outside the repo, not bilingual. Switch to JSON if the project renders notes in-app. |

### T-009: `DATABASE_URL` is normalised to the psycopg 3 driver

| | |
|---|---|
| **Decision** | `database.normalize_database_url()` rewrites `postgresql://` and `postgres://` to `postgresql+psycopg://` before the engine is created. `.env.example` uses the explicit `postgresql+psycopg://` form. Other schemes (SQLite in tests) pass through unchanged. |
| **In plain words** | A normal database address now just works; before, a new project would not start because the database driver could not be found. |
| **Reasoning** | `requirements.txt` installs psycopg 3 only, but SQLAlchemy maps a plain `postgresql://` URL to psycopg2, so the template's own `.env.example` value raised `ModuleNotFoundError: psycopg2` at startup. Found while building voice-vault. Fixing it in code also repairs `.env` files that were copied from the old example. |
| **Rejected alternatives** | (A) only change `.env.example` — leaves existing `.env` files and hand-written URLs broken; (B) install psycopg2-binary as well — a second driver for the same database. |

### T-010: `merge-to-main.sh` never leaves the repository half-merged

| | |
|---|---|
| **Decision** | `merge-to-main.sh` runs under `set -e` and refuses to start while a merge is in progress (`MERGE_HEAD`) or tracked files have uncommitted changes. It syncs local `main` with origin (`--ff-only`) first, then dry-runs the merge (`--no-commit --no-ff`, then `--abort`). A conflict stops it before anything changed and lists the files and the commands to resolve them. Checked by `scripts/test_deploy_scripts.py`. |
| **In plain words** | Merging from the terminal either works completely or stops with clear instructions. It never leaves a half-finished merge behind. |
| **Reasoning** | ZenTallyBot D-185, from the trading bot (its D-215): with conflicting files `set -e` stopped mid-merge, the tree stayed in MERGING without instructions, and the next `git push` published something other than the merge. The logic is pure git and fits every project. |
| **Rejected alternatives** | (A) Resolve conflicts in favour of the branch automatically: right in the cherry-pick case, a guess in general; (B) no `set -e`: a hard stop becomes a silent run after a failed merge |

### T-011: `redeploy.sh` started from a terminal runs detached from it

| | |
|---|---|
| **Decision** | Started from a terminal, `redeploy.sh` re-runs itself with `setsid nohup` behind a `flock` on `/tmp/<directory>-redeploy.lock` and writes to `redeploy.log` (gitignored). The terminal only follows that log. The detached run ignores SIGHUP and writes its exit code as the last log line, which the terminal takes over. Ctrl-C is forwarded to the deploy's process group and aborts it (exit 130). A second start while one runs is refused. Only after a deploy that ended with 0 does the terminal follow `docker compose logs -f app`; Ctrl-C there just stops watching (exit 0). Without a terminal (the deploy pipeline) the script runs inline as before. Checked by `scripts/test_deploy_scripts.py`. |
| **In plain words** | A dropped SSH connection no longer stops a deploy halfway, with the app already stopped. Ctrl-C still does. |
| **Reasoning** | The deploy stops the app before it starts the new image. A hangup in between left the app down until someone noticed. From the AI video factory (its D-075) and ZenTallyBot (D-186, with the log following moved out of the detached run). SIGHUP and SIGINT are different signals, so the script can survive one and obey the other. |
| **Rejected alternatives** | (A) Tell the mentor to use `screen` or `tmux`: a habit, easily forgotten; (B) ignore SIGINT too: a deploy that goes wrong could not be stopped |

### T-012: `redeploy.sh` refuses to run while the shell overrides a key from `.env`

| | |
|---|---|
| **Decision** | Before anything else, `redeploy.sh` reads the keys of `.env` and aborts with exit 1 when the shell exports one of them with another value. The message names the keys and the `unset` command, never the values. Equal values pass. Quotes, a leading `export`, CRLF lines and an inline ` # comment` after an unquoted value are read as docker compose reads them. Checked by `scripts/test_deploy_scripts.py`. |
| **In plain words** | A setting left over in the terminal from another project can no longer slip into this deploy unnoticed. |
| **Reasoning** | docker compose takes an exported shell variable over the same key in `.env`. In ZenTallyBot (D-189) prod values left in a shell went into a staging deploy: the app got the prod database user, the next run the prod port. Several projects share one server here (`SETUP.md`), so the same can happen with `COMPOSE_PROJECT_NAME` or `PORTS_PREFIX`. Unlike ZenTallyBot, `.env.example` has inline comments, so the guard strips them: without that, an equal `PORTS_PREFIX` counted as different. |
| **Rejected alternatives** | (A) Unset the keys inside the script: would hide the mistake instead of naming it; (B) warn only: the deploy would still run with the wrong values |

### T-013: Images are built with the layer cache; `./redeploy.sh --no-cache` builds them anew

| | |
|---|---|
| **Decision** | `redeploy.sh` builds `app` with `docker compose build app`, so it reuses the layers `app-tests` was tested with. `app-tests` is rebuilt when `requirements.txt` changed. `--no-cache` rebuilds both without the build cache (and restarts the `app-tests` watcher); any other argument aborts with the usage line. The requirements hash is written only after a successful `app-tests` build. Checked by `scripts/test_deploy_scripts.py`. |
| **In plain words** | A normal deploy is faster and runs exactly the library versions the tests used. Fresh library versions come with `./redeploy.sh --no-cache`. |
| **Reasoning** | ZenTallyBot D-191 and the AI video factory D-251. The template used to build `app` with `--no-cache` on every deploy, while `app-tests` kept its cached layers until `requirements.txt` changed: the app could run newer versions of unpinned packages than the tests had seen. With the cache both normally reuse one `pip install` layer (until the build cache is pruned), and `--no-cache` refreshes both before the tests run. A failed `app-tests` build used to write the hash anyway, so every later deploy tested on the old image. |
| **Rejected alternatives** | (A) Keep `--no-cache` on every build: slower, and the app ran untested versions; (B) pin every dependency: the right long-term fix, a larger change per project (`checklist.md` asks for pins on new ones) |

### T-014: The tests run on four workers (pytest-xdist) (watcher part superseded by T-029)

| | |
|---|---|
| **Decision** | `pytest-xdist==3.8.0` (MIT) in `app/requirements.txt`. `redeploy.sh` runs `pytest -n 4 --testmon`; the `app-tests` service runs its first pass with `-n 4` and the watcher with `ptw . --delay 2 --testmon -n 4 -v`. `app-tests` `mem_limit`/`memswap_limit` go from 512m to 1g. Checked by `scripts/test_deploy_scripts.py`. |
| **In plain words** | The tests run on four processes at once. Once a project has many tests, the deploy waits much less for them. |
| **Reasoning** | AI video factory D-250 (342 tests: 105 s → 31 s) and ZenTallyBot D-192 (1958 tests: 64 s → 22 s). testmon keeps its selection across the workers: a second run without a change runs no test and exits 0. The bare template (33 tests) takes 2.2 s on four workers against 0.6 s in one process, because starting the workers costs more than the tests; that turns around once a suite takes about 10 s. Measured here: four workers plus the controller peak at 337 MB; every worker holds its own interpreter, so the limit grows with the project. |
| **Rejected alternatives** | (A) `-n auto`: the worker count would follow the server's cores, and the memory limit could not be set for it; (B) xdist only when a project needs it: every project built from the template would have to rediscover it |

### T-015: Database backups run as an Ofelia job on the host, no `db-backup` container

| | |
|---|---|
| **Decision** | Supersedes T-003. The `db-backup` service is removed. The `db` service carries Ofelia labels (`ofelia.enabled=true` and `ofelia.job-exec.backup-<COMPOSE_PROJECT_NAME>.{schedule,command,user}`); Ofelia, which runs on the host (on the owner's server: callisto-services), executes `scripts/db-backup.sh` inside the running `db` container as `HOST_UID:HOST_GID`. Dumps go to `./volumes/backups` (mounted into `db`), pruned after `BACKUP_RETENTION_DAYS` (default 7). `BACKUP_SCHEDULE` (Ofelia cron with seconds, default `0 0 */4 * * *`) replaces `BACKUP_INTERVAL`. The job name carries the Compose project name, because Ofelia job names are global on the host; every project needs a unique `COMPOSE_PROJECT_NAME`. The script writes to a temporary file first and checks the result with `gzip -t` and a minimum size, so a failing `pg_dump` cannot leave a truncated backup that looks valid; dumps are readable for the owner only. `redeploy.sh` creates `volumes/backups` with mode 700, refuses to deploy when the folder is not writable for the deploy user, and starts with `--remove-orphans`, which removes an old `db-backup` container. Taken over from voice-vault (its T-010 and D-007). Checked by `scripts/test_deploy_scripts.py`. |
| **In plain words** | The server's shared scheduler (Ofelia) makes the database backups, instead of an extra container in every project. |
| **Reasoning** | Owner decision. The host already runs Ofelia; one scheduler for all projects replaces one idle container per project, and every new project had to remove that container by hand. T-003 rejected Ofelia labels because the daemon lived outside the repo; it is now part of the host's standard setup. The price: without a running Ofelia no project gets a backup, and nothing in the project notices. |
| **Rejected alternatives** | (A) keep the loop container: one more container per project, duplicate of the host scheduler; (B) host cron: invisible in the repo |

### T-016: Onboarding replaces the template's identity in `README.md` and `.env.example`

| | |
|---|---|
| **Decision** | The onboarding skill (§3) rewrites the title and introduction of `README.md` for the project, replaces "Starting a new project" with a map of the project's documents, and renames `zenplate` in `.env.example` (`COMPOSE_PROJECT_NAME`, `POSTGRES_DB`, `POSTGRES_USER`, `DATABASE_URL`) to the project's short name. `app/tests/test_template_identity.py` checks both files once the "ONBOARDING NOT DONE" banner is gone; in the template itself, and in the `app-tests` container where the repository root is not mounted, it skips. |
| **In plain words** | A new project's front page on GitHub says what the project is, not "Zenplate". |
| **Reasoning** | Owner decision after fieldnotes.care: weeks after onboarding the README still introduced the template, and `.env.example` still suggested `COMPOSE_PROJECT_NAME=zenplate`, which collides with other projects' Ofelia backup jobs on the same host (T-015). A checklist item alone did not catch it; the test does, on the first pull request after onboarding. |
| **Rejected alternatives** | (A) A rule in `CLAUDE.md` — immutable and hash-verified; (B) a reminder in `SETUP.md` only — the mentor reads it once, Claude does the onboarding; (C) a separate README for the template — GitHub shows the root README of a template repository, so the template needs its own. |

### T-017: Only the owner or the mentor makes a decision FINAL (amended by T-024)

| | |
|---|---|
| **Decision** | Every entry in `DECISIONS.md` has a **Decided by** row. `FINAL` requires it to start with `Owner` or `Mentor`, with their words; a choice Claude makes on its own is `TENTATIVE` until one of them confirms it. Restrictions ("no JavaScript", "no library X") count as decisions and never go into a rule file such as `.claude/project.md` without the owner's words (`collaboration.md` §3, onboarding skill §6). `app/tests/test_decision_log.py` fails on a `FINAL` entry without such a row; in the template, whose log is empty, and in the `app-tests` container, where the repository root is not mounted, it has nothing to check. |
| **In plain words** | Claude can no longer turn its own guess into a rule that later sessions treat as yours. |
| **Reasoning** | Owner decision after fieldnotes.care (2026-12-16): "Wie zur Hölle kommst du darauf, dass ich kein JavaScript verwenden will?" That was the third project with a "no JavaScript" rule nobody asked for. In fieldnotes.care Claude wrote it as `FINAL` into D-001 and `project.md`; in denniswinter.de a Claude session put it into `CLAUDE.md`. Every later session read it as the owner's rule and followed it. A rule only Claude wrote has to look different from one the owner gave. |
| **Rejected alternatives** | (A) A rule in `CLAUDE.md` — immutable and hash-verified; (B) a checklist line only — the "no JavaScript" rule passed every checklist, because Claude believed it; (C) banning restrictions outright — some are right, they just need the owner's word. |

### T-018: One working branch; pull requests only with a GitHub runner; no tests on a plain push (amended by T-024)

| | |
|---|---|
| **Decision** | Amends T-007. Every Claude conversation about a repository works on the same branch, `claude/work`; there is no branch per feature, requirement or conversation. Claude opens a pull request only if `.claude/project.md` says "Deployment by GitHub runner: `yes`"; the default is `no`, and the mentor changes it when the runner is set up (`SETUP.md` §4). Otherwise the push is the end: no pull request, and no message that none was opened. `ci.yml` runs on pull requests only. With a runner, T-007 applies unchanged: pull request, merge, version bump, deploy. The rules stand in `.claude/project.md`, "Branch and pull requests", and bind in both modes. |
| **In plain words** | Claude always works in the same place and simply delivers. Pull requests appear only where merging one starts the automatic deployment. |
| **Reasoning** | Owner decision, 2026-12-19. A test run after a push helps nobody when the push is the last step; the deploy runs the tests itself (`redeploy.sh`). A pull request without a deployment behind it is a click without effect, and so is the repeated remark that none was created. An explicit switch is needed because `deploy.yml` ships with every project and says nothing about a runner. |
| **Rejected alternatives** | (A) Delete `ci.yml`: with a runner the owner decides by its green or red check whether to merge; (B) detect the runner from `deploy.yml` or the `DEPLOY_DIR` variable: the file is always there, and Claude often cannot read the variable; (C) a rule in `CLAUDE.md`: immutable and hash-verified |

### T-019: Error classes are ruled out on record, after asking; the first is silent data loss through arbitrary caps (amended by T-024)

| | |
|---|---|
| **Decision** | `.claude/error-classes.md` lists the kinds of mistakes that must not happen again. When Claude did something unasked and the user objects, Claude names the class and asks "Soll ich diese Fehlerklasse generell ausschließen?"; only a yes puts it on the list. EC-001 rules out caps on data that nobody asked for or that cut silently. `app/tests/limits.py` checks the Python code in `app/` for it, started by `conftest.py` at the beginning of every pytest session: a cap needs `# limit: D-NNN` or `REQ-NNN` (decided by the owner or mentor, or approved) or `# no loss: <reason>`, otherwise the session stops with exit code 1, and so does the deploy. In the `app-tests` container, where the repository root is not mounted, only the form of the reference is checked. The template's own cases are gone: `String(255)` and `VARCHAR(64)` in `database.py`, the "truncated copy" of prompts in `llm.md`. |
| **In plain words** | If Claude does something you did not want, it asks whether to rule that out for good. The first such rule: no more invented limits that make data disappear unnoticed. |
| **Reasoning** | Owner decision, 2026-12-19. A cap like `rows[:50]` passes every test with little data and fails in production without an error. A rule alone does not hold (T-016, T-017), so there is a check. The first version was a normal test; `--testmon`, which the deploy uses, skipped it after a change to the code it should check. |
| **Rejected alternatives** | (A) A checklist line only: Claude believes its own caps are sensible; (B) a normal test: skipped by testmon in the deploy; (C) a ruff rule: ruff has none for slices or limits; (D) record classes without asking: Claude's guess would become the user's rule (T-017) |

### T-020: The Ofelia on the host is the only scheduler; no Ofelia container in a project

| | |
|---|---|
| **Decision** | Extends T-015 from backups to every scheduled job. Ofelia runs once on the host (callisto-services); a project defines its jobs as `job-exec` labels on the service they run in, named `<job>-<COMPOSE_PROJECT_NAME>`. App jobs are functions in `app/jobs.py`, started as `python jobs.py <name>`. A project contains no Ofelia container, no scheduler library, no crontab and no `sleep` loop. With several app instances the labels go on `app-1` only, which replaces the `scheduler` service and the Redis leader locks in `scaling.md`. Schedules run in Ofelia's timezone, `Europe/Berlin`; a project with another `TZ` names its zone in the schedule (`CRON_TZ=`). The backup files carry local time in their name (`BACKUP_TZ`), while Postgres stays on UTC. Rules and example: `.claude/deployment.md`, "Scheduled jobs". |
| **In plain words** | Everything that has to happen at a certain time is started by the one scheduler that already runs on the server. |
| **Reasoning** | Owner decision, 2026-12-19: "wir sollten auch Ophelia zum Schedulen generell nutzen, aber keinen eigenen Ophelia-Container starten in dem Projekt." One place shows all jobs of all projects, and a job runs once however many app instances exist. A second Ofelia on the host would read the labels of all containers as well and start every job twice, unless it is filtered to its own project. The price is the one from T-015: without a running Ofelia no job runs, and nothing in the project notices. |
| **Rejected alternatives** | (A) A scheduler in the app: needs a lock as soon as there are two instances, and its jobs are invisible from outside; (B) an Ofelia container per project, as a rule from April 2026 had it: one more container per project and the double starts described above; (C) host cron: invisible in the repo |

### T-021: `merge-to-main.sh` takes along what other sessions pushed to the branch

| | |
|---|---|
| **Decision** | Before it touches `main`, the script merges `origin/<branch>` into the local branch. A conflict there aborts the merge, names the files and leaves branch and `main` as they were. If the final push of the branch is rejected because somebody pushed during the run, it says so; the next run takes that work along. Never a rebase, never a force push. The check for uncommitted changes (T-010) now runs first. |
| **In plain words** | If two Claude conversations worked on the project, merging brings the work of both to `main`. |
| **Reasoning** | T-018 puts all sessions on one branch. Commits pushed from another session were missing from `main`, and the script ended with a rejected push (reproduced). The fix was on an old branch that was never merged. |
| **Rejected alternatives** | (A) Only refuse and ask for a `git pull`: one more manual step for the normal case; (B) rebase: rewrites commits that are already pushed |

### T-022: The placeholder `main.py` stays alive until Docker stops it

| | |
|---|---|
| **Decision** | `main()` waits after "Ready." until `SIGTERM` arrives, then ends cleanly. A project replaces the wait with its server or run loop. |
| **In plain words** | A new project can be deployed right away, even before it contains any function of its own. |
| **Reasoning** | `main()` returned at once, so the container restarted forever and the first deploy of every fresh project failed its health check (T-004). The signal handler matters because Python is process 1 in the container, where an unhandled `SIGTERM` is ignored: without it every deploy waits ten seconds for Docker to kill the app. |
| **Rejected alternatives** | (A) An endless `sleep`: same effect, but ignores `SIGTERM`; (B) a small web server as placeholder: the template does not know yet whether the project has one |

### T-023: The deploy checks the configuration first; the app container gives up its privileges

| | |
|---|---|
| **Decision** | `redeploy.sh` runs `docker compose config -q` before the tests and stops when the file is invalid or a variable is not set. `POSTGRES_PASSWORD=change-me` is a warning, not a stop. `app` runs with `cap_drop: [ALL]` and `no-new-privileges`; a project that needs a capability adds exactly that one with `cap_add`. `.gitignore` covers `.env.*` (except `.env.example`), `*.sql`, `*.sql.gz`, `*.pem` and `*.key`. |
| **In plain words** | A forgotten setting stops the deploy while the app is still running. Passwords, keys and database dumps do not end up on GitHub by accident. |
| **Reasoning** | Docker Compose only warns about a missing variable, exits with 0 and continues with an empty value (checked with v2.24.3), so the running app was replaced by one without its database. The app runs as a normal user and needs no capability. The password stays a warning because an existing database keeps its old password until it is changed there as well. |
| **Rejected alternatives** | (A) Relying on the exit code of `docker compose config`: misses the missing variable; (B) `${VAR:?}` in `docker-compose.yml`: has to be remembered for every new variable; (C) a read-only file system: depends on what a project writes |

### T-024: Claude's own working rules stand in `CLAUDE.md`; `.claude/` holds stack, setup and mode

| | |
|---|---|
| **Decision** | Amends T-017, T-018 and T-019. Rules about Claude's own behaviour that hold in every project, whatever its stack and collaboration mode, stand in `CLAUDE.md`: one working branch, no feature branches (Rule 2, from T-018); FINAL only with the user's words, no restriction without them (Rule 3, from T-017); no widened scope (Rule 5); no pushing or merging to `main` (Rule 6); no test weakened to get green, no claim without the command that proves it (Rule 8); ask first before data loss, removing a feature, running costs or a non-permissive licence, and never invent domain facts (Rule 13); no silent data loss (Rule 14, EC-001); the error-class procedure (Rule 15, from T-019). Two generic security rules join Rule 6: application containers drop all capabilities (from T-023), every HTTP endpoint counts as public. Two `CLAUDE.md` rules that contradicted template decisions are corrected: Rule 6 no longer asks for feature branches (T-018), Rule 11 describes `COPY *.py` instead of a `COPY` line per file (T-001). Rule numbers 0–12 are unchanged, so every `Rule N` reference stays valid. `.claude/` keeps what depends on the stack, the setup or the mode and points to the rules instead of repeating them: the branch name and the pull request switch (`project.md`), the error-class list, its format and its check (`error-classes.md`), the owner-mode additions (`collaboration.md`). Claude still never changes `CLAUDE.md` (Rule 0): a rule Claude adds goes into `.claude/`. |
| **In plain words** | The rules that keep Claude careful and honest now stand in the protected file, where no Claude session can soften them. The other files describe this project's setup and point to those rules. |
| **Reasoning** | Owner decision, 2026-12-21: "Erstelle eine saubere, gute CLAUDE.md auf einem Branch, räume die Regeln in .claude auf", together with "Keine Feature-Branches" and "COPY *.py is the way". The two security rules in Rule 6 were Claude's proposal; the owner confirmed them on 2026-12-21: "Regeln bleiben". The rejection of "a rule in `CLAUDE.md`" in T-016 to T-018 stands: Claude does not change `CLAUDE.md`. Only the owner moves a rule there, as here: Claude drafted the file on the owner's instruction, the owner merges it and updates the hash check. A rule that restrains Claude belongs where Claude cannot edit it: in fieldnotes.care a session wrote an invented restriction into `project.md`, and every later session followed it (T-017). Several of these rules stood in up to three files (`testing.md`, `collaboration.md`, `checklist.md`), and copies drift. |
| **Rejected alternatives** | (A) Keep them in `.claude/`: the rules against self-made rules would stay editable by the one they restrain; (B) renumber `CLAUDE.md` by topic: breaks every `Rule N` reference in this and in derived repositories; (C) move the stack rules as well (migrations, dates, Ofelia): they differ per project and would make `CLAUDE.md` change with every template decision. |

### T-025: Ten binding rules for user interfaces, and nobody calls a page done without having looked at it

| | |
|---|---|
| **Decision** | `.claude/ui.md` holds ten rules with checkable values, a list of what makes a page look generated, and an order of work: name the question, split into pages and tabs, build with realistic data, look at the rendered page on desktop and phone width as a step of its own, show the owner the screenshot. Several lists or views of one subject become tabs. New and changed entries are marked with colour and word. The checklist and the requirement template point to it. |
| **In plain words** | Pages are clear, good to look at and show what has changed. Claude checks them with its own eyes before you see them. |
| **Reasoning** | Owner, 2026-12-19: the interface of every project built on the template was a source of frustration. The template had no rule for interfaces, so each project collected the same complaints anew: one endless page, tabs only after asking, random order, numbers without a link, changes nobody could see (threat-radar D-080, D-092, D-107, D-113, D-116; tech-radar D-042, D-047, D-066, D-071, D-080). The rules join those decisions with current guidance (sources in the file). Exact values instead of adjectives, and a review separate from building, because a model asked for "modern and clean" falls back to its defaults. |
| **Rejected alternatives** | (A) A frontend framework or component library: a large dependency that does not decide what belongs on a page; (B) only a list of banned styles: the model moves on to the next default; (C) an automatic check of the rules: contrast and sizes can be tested, clarity cannot |

### T-026: New projects start with a finished look

| | |
|---|---|
| **Decision** | The template ships the look the owner approved: one stylesheet with tokens (light and dark), a page frame, building blocks for tabs, change marks, filters, pages, empty lists and form fields, a small script, and two example pages with a server to view them. `app/ui.py` renders with Jinja2 and works with any web framework. The examples live in `app/tests/` and stay out of the image. A project without a website deletes these files during onboarding. |
| **In plain words** | The first page of a new project already looks like the bike workshop example. Only the content, the name and, if wanted, the accent colour change. |
| **Reasoning** | Owner, 2026-12-19, after seeing the example page: "Ja, aufnehmen" to making this look the starting template for new projects. Rules alone (T-025) leave every project to invent its appearance again. A page to copy leaves less room for invention than a description of one. What can be measured (contrast, sizes, spacing, counts that match the list they open) is tested in `tests/test_ui.py`. |
| **Rejected alternatives** | (A) A component library or CSS framework: a large dependency with a look of its own; (B) a frontend framework: `architecture.md` §5, and nothing here needs it; (C) shipping a web server with the pages: the template does not know whether a project has one (T-022); (D) only a picture or description of the look: gets rebuilt differently each time |

### T-027: The test watcher stops while the deploy tests run and keeps `.testmondata` when it starts (superseded by T-029)

| | |
|---|---|
| **Decision** | `redeploy.sh` stops the watcher `app-tests` before its test run and starts it again right after, also when the tests failed; with a rebuilt test image it is taken down and started with the new image, as before. The watcher's command deletes only `.pytest_cache` on start, no longer `.testmondata`. The deploy test run lists the 30 slowest tests and fixtures (`--durations=30`). |
| **In plain words** | During a deploy only one test run uses the server, and a restarted watcher does not throw away what testmon knows. |
| **Reasoning** | Signalwerk D-310, owner 2026-12-31: "Both changes". The watcher and the deploy test run share `./app` and `.testmondata`; after `git pull` the watcher started its own run beside the deploy's. Restarting it with the old command would delete the `.testmondata` the deploy had just written and leave the next deploy without data, so it would run everything. Taken into the template on the owner's order: "Erstelle einen PR auf main von stpn108/zenplate, der die optimierungen beim Testen enthält". |
| **Rejected alternatives** | (A) `docker compose pause` instead of `stop`: a watcher frozen in the middle of a run could hold the SQLite lock on `.testmondata`; (B) leaving both running: two suites compete for the same cores |

### T-028: Test databases are built once per test process, copied per test, and do not wait for the disk

| | |
|---|---|
| **Decision** | A session fixture `schema_file` in `tests/conftest.py` builds every table once per test process (once per xdist worker); `db_session` copies it into its in-memory database with SQLite's backup. An SQLAlchemy `connect` listener sets `PRAGMA synchronous=OFF` on every SQLite connection a test opens. The app's own database settings do not change. |
| **In plain words** | The schema is built once per worker instead of once per test, and a test's throwaway database no longer waits until each commit is on the disk. |
| **Reasoning** | Signalwerk D-315 and D-318 (owner: "Copy per test"; "ja, D-317 als FINAL eintragen"), measured 2026-12-31. Building the schema cost 0.15 to 0.25 s per test; a copy 0.0002 s. On the server an SQLite commit with syncs took 28.33 ms, without 0.03 ms; a test there made about 420 syncs. The full run went from about 3.4 s to 0.47 s per test on the server, and a test that waited for a background job no longer ran into its 30 s timeout. A test database is thrown away after the test; losing it in a crash costs nothing. Taken into the template on the owner's order: "Erstelle einen PR auf main von stpn108/zenplate, der die optimierungen beim Testen enthält". |
| **Rejected alternatives** | (A) One database for all tests, emptied after each test: IDs run on, and the order of tests would start to matter; (B) each test in a rolled-back transaction: background work commits in connections of its own; (C) a tmpfs for `/tmp` in `app-tests`: counts against the container's memory limit |

### T-029: No permanent test watcher on the server

| | |
|---|---|
| **Decision** | (1) `app-tests` is no longer a running service. It gets the Compose profile `tests`, so a plain `docker compose up` leaves it out; it has no `restart` and no `ptw`. Its command is the plain test run `pytest -n 4 --testmon`. (2) `redeploy.sh` runs it once per deploy with `docker compose run --rm app-tests pytest -n 4 --testmon --durations=30` (the `--durations=30` of T-027 stays) and no longer stops, takes down or starts a watcher. (3) `pytest-watcher` leaves `requirements.txt`. Supersedes T-027 and the watcher part of T-014. |
| **In plain words** | Tests on the server run only when a deploy runs them. Between deploys no test container is left running. |
| **Reasoning** | Signalwerk D-354, owner 2027-01-01: "diesen Watcher, den braucht's doch irgendwie gar nicht, oder?", then "Bau ihn aus, auch aus Zen Blade." The server checkout only changes through `git pull` in the deploy, and the deploy tests exactly that change. The watcher tested nothing new: during the deploy it was stopped (T-027), afterwards everything was already tested. It ran beside the deploy tests before T-027, shared `.testmondata` with them, needed its own memory, and its output stood only in `docker logs`. Compose starts a service with a profile when the command names it (`run`, `build`), so the deploy needs no `--profile`. |
| **Rejected alternatives** | (A) Keep the watcher stopped after each deploy without a profile: a plain `docker compose up -d` would start `app-tests` with the image's own command. (B) Delete the service: the deploy test step needs its image, mounts and limits. |
