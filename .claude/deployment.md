# Deployment

## Architecture

```
docker-compose.yml
├── db          Postgres 16, healthcheck pg_isready; Ofelia labels run scripts/db-backup.sh into ./volumes/backups (T-015)
├── app         Production app (own image, no volume mount), healthcheck via healthcheck.py
└── app-tests   Test runner (same image, ./app mounted, pytest -n 4 --testmon in watch mode)
```

- All app containers run as the host user via `HOST_UID`/`HOST_GID`
  (exported by `redeploy.sh`). Postgres manages its own user.
- Every service has `mem_limit` + `memswap_limit` so one runaway container
  cannot take the host down.
- `TZ` comes from `.env` (default `Europe/Berlin`).
- **One `app` service is the default.** Instances are named `app-1..N`
  behind HAProxy only when scaling is measured as necessary; never
  `bot-*` / `api-*`. Layout, prerequisites and rolling deploy:
  `.claude/scaling.md`.

## Docker image

- `Dockerfile` copies `*.py`; `.dockerignore` excludes tests and tooling.
  A new module never needs a Dockerfile change. Non-Python assets
  (templates, static files, data) DO need a `COPY` line.
- `APP_VERSION`, `GIT_COMMIT`, `BUILD_TIME` are build args baked in as env
  vars; `version.sh` and the post-deploy check read them.

## Deploy flow

With a GitHub runner (`project.md`, "Deployment by GitHub runner": `yes`).
Without one there is no pull request: Claude pushes the working branch, then
`./merge-to-main.sh` and `./redeploy.sh` in a terminal.

```
Claude:          working branch → push → pull request
GitHub Actions:  "Tests" (ci.yml) on the PR: green or red next to the Merge button
Owner:           reads "What changes for users", presses Merge on GitHub
GitHub Actions:  "Auto-bump version" (VERSION += 0.1) on main
                   └── on completion: "Deploy" on the self-hosted runner
Server (runner): cd $DEPLOY_DIR && git pull && ./redeploy.sh
                   ├── shell overrides a key from .env → stop (T-012)
                   ├── pytest -n 4 --testmon in the app-tests container (four workers, T-014)
                   ├── FAIL → stop, nothing deployed, workflow red
                   ├── build image (layer cache, T-013) while old app keeps running
                   ├── stop / rm / up -d app
                   └── wait healthy + verify GIT_COMMIT == built commit, else FAIL
GitHub Actions:  comment on the merged PR: ✅ Deployed vX.Y / ❌ failed + log tail
```

- **The owner never uses a terminal.** Their interface is the pull
  request, the `Tests` check, the Merge button and the Actions tab.
- Branch rules on `main`: block force pushes and deletions only. Required
  checks or a PR requirement reject the version-bump push; Deploy still
  runs, but the version number stops advancing. The gate is the server
  run, not the Merge button. Full setup: `SETUP.md`.
- `./redeploy.sh` is the only deploy path, manual or automated. Both behave
  identically. `./merge-to-main.sh` is the terminal alternative to the
  Merge button.
- `ci.yml` (GitHub-hosted, SQLite) runs on pull requests only, never on a
  plain push (T-018). It is feedback; the gate is the server run inside
  `redeploy.sh`.

## Self-hosted runner setup (once per project that deploys automatically)

1. On the server, as the deploy user (the one owning the checkout and
   `volumes/`), install a GitHub Actions runner in its own directory
   (`~/actions-runner/<repo>`): Repo → Settings → Actions → Runners → New
   self-hosted runner. Name `<repo>-deploy`, label `deploy`. Install it as
   a service. A runner belongs to exactly one repository; several projects
   on one server means one runner each, which is how they stay isolated.
2. The deploy user must be in the `docker` group.
3. Repo → Settings → Variables → Actions: `DEPLOY_DIR` = absolute path of
   the checkout (the directory with `docker-compose.yml`, `.env`, `volumes/`).
4. Keep the repository **private**. A self-hosted runner on a public repo
   executes code from anyone's pull request.
5. Test: merge a trivial PR, watch Actions → Deploy. Step-by-step: `SETUP.md`.

## Scripts

| Script | Purpose |
|--------|---------|
| `redeploy.sh` | Tests → build → deploy → verify. Aborts on first failure. From a terminal it runs detached, log in `redeploy.log` (T-011); refuses shell overrides of `.env` (T-012); `--no-cache` rebuilds the images without the build cache (T-013) |
| `merge-to-main.sh` | Terminal alternative to the Merge button; never leaves a half merge (T-010) |
| `scripts/test_deploy_scripts.py` | Tests for both scripts. Run on the host, not in a container: `python3 scripts/test_deploy_scripts.py` |
| `version.sh` | Repo version vs. running container |
| `scripts/db-backup.sh` | pg_dump + retention, run by the Ofelia job defined by labels on `db` (T-015) |

## Network & security posture

- Ports are bound to `127.0.0.1` only. Anything reachable from outside goes
  through a reverse proxy on the host with TLS.
- **Every HTTP endpoint is treated as publicly reachable**, even when only
  a proxy should forward to it. Authenticate and validate accordingly.
- Secrets only in `.env` (never committed) or the platform's secret store.
- Deployment configuration (`docker-compose.yml`, `.github/`, scripts)
  changes need explicit approval (`CLAUDE.md` Rule 11).
