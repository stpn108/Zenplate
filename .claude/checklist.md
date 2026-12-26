# Change Checklist

Before reporting any task as done, verify:

**Requirement & scope**
- [ ] Behaviour change? → `requirements/REQ-NNN-*.md` exists and is `APPROVED`
- [ ] Stayed inside that requirement? Anything extra → Roadmap or new requirement
- [ ] New domain term? → `.claude/glossary.md` updated first
- [ ] Architecture/design decision? → `DECISIONS.md`, immediately; FINAL only with the owner's or mentor's words, otherwise TENTATIVE (`CLAUDE.md` Rule 3)
- [ ] Touches a `FINAL` decision or `architecture.md` rule? → stop, escalate

**Code**
- [ ] New DB table? → Model in `database.py`
- [ ] New DB column / index / data fix? → Model + numbered migration in `MIGRATIONS`
- [ ] Migration idempotent, no `commit()` inside?
- [ ] New non-Python asset the container needs (template, data file)? → `COPY` in `Dockerfile`
- [ ] New env variable? → `docker-compose.yml` + `.env.example` + README
- [ ] New external dependency or optional extra? → `requirements.txt`, pinned
- [ ] User-facing text? → `strings.py` (DE + EN)
- [ ] Time-based logic? → `utils.local_today()` / `utils.now_utc()`, NOT `datetime.now()`
- [ ] Scheduled job? → function in `jobs.py` + Ofelia labels on the service; no scheduler in the app, no Ofelia container (T-020)
- [ ] Domain number computed? → in exactly one function
- [ ] Feature with data? → which table logs it, `created_at` present?
- [ ] Any number that caps data (slice, `limit`, `max_…`, first page only)? → asked for and reported, or removed (`CLAUDE.md` Rule 14)
- [ ] Secrets? → environment variable, NEVER in code or git

**Verification**
- [ ] Tests for every acceptance criterion, `cd app && pytest` green (includes ruff)
- [ ] No test weakened, skipped or deleted to get green
- [ ] Page added or changed? → looked at in a browser at 1280 px and 390 px against `.claude/ui.md`, screenshot shown to the owner
- [ ] Breaking change? → **Ask first**, then bump `VERSION` to next major

**Communication**
- [ ] `README.md` or `.env.example` still describe Zenplate instead of the project? → onboarding skill §3 (T-016)
- [ ] User-visible change? → entry in `RELEASE_NOTES.md` (see `.claude/release-notes.md`)
- [ ] Working branch pushed (`.claude/project.md`). Only with a GitHub runner: pull request opened with the template, `Tests` check green
- [ ] Requirement set to `IMPLEMENTED` with version and tests (after merge)
- [ ] User objected to something Claude did unasked? → name the class and ask whether to rule it out for good (`CLAUDE.md` Rule 15)
- [ ] Owner report: what changed for you / what is open / what I need
