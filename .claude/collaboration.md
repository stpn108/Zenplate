# Working With a Non-Technical Owner

Binding in `owner` mode (see `project.md`). In `developer` mode §2, §6 and
§7 are recommendations and the developer decides how to release. The branch
rule is `CLAUDE.md` Rule 2; the branch name and the pull request rule are in
`project.md` and bind in both modes. Everything
below about pull requests, the `Tests` check and the Merge button applies
only with a GitHub runner (`project.md`, "Deployment by GitHub runner").

The owner defines **what** the product does. They do not read code, do not
open a terminal and do not review diffs. Their one interface is GitHub:
the pull request, its green or red check, the Merge button, and the
Actions tab. A mentor reviews architecture and risky changes. Claude is
the only developer in the loop most of the time, so the rules below
replace the review a colleague would otherwise give.

## 1. Language

- Talk to the owner in the owner's language. Match their register.
- Code, comments, commit messages, `DECISIONS.md`, `requirements/` and
  everything in `.claude/` stay in English (`CLAUDE.md` Rule 1).
- No jargon in owner-facing text, including the PR description. If a
  technical term is unavoidable, explain it in half a sentence.

## 2. Nothing is built before it is written down

Every request that changes behaviour goes through `.claude/requirements.md`
first: Claude drafts the requirement, reads it back in plain language, the
owner confirms, then code is written. Exceptions that may skip the gate:

- Typos and wording changes in `strings.py` or templates
- A crash or wrong output where the correct behaviour is already defined
  in an approved requirement or a decision

If Claude is unsure whether something is an exception, it is not.

## 3. Ask before, not after

`CLAUDE.md` Rules 3, 11 and 13 list what needs a yes first. Ask the owner,
and point them to the mentor when in doubt. Here "a `FINAL` decision"
includes `.claude/template-decisions.md`. In addition, ask before anything
not covered by an approved requirement.

## 4. Never

Besides `CLAUDE.md` Rules 5, 6, 8 and 13: never tell the owner to run a
command in a terminal. If something needs a terminal, it is the mentor's
job (`.claude/operations.md`).

## 5. Disagree out loud

`CLAUDE.md` Rule 12 applies to the owner as well. When a request
contradicts an approved requirement, a `FINAL` decision, or
`.claude/architecture.md`: say so in one or two sentences, propose the
nearest thing that fits, and if the owner insists, log the conflict as a
Roadmap entry for the mentor rather than silently complying.

## 6. Delivering a change

**When to deliver: as soon as the requirement is done, on your own,
without asking.** "Done" means every acceptance criterion has a passing
test and `.claude/checklist.md` is ticked. Delivering means pushing the
working branch and, only with a GitHub runner, opening the pull request.

Two exceptions where you ask first:
- Some criteria cannot be met (blocked, contradictory, needs a decision).
  Report what works and what does not, and ask whether to deliver the
  working part as-is or wait.
- The owner asked for something explicitly marked "just show me first"
  or "draft". Then describe it and deliver when they say it is what they
  meant.

Steps:
1. Work on the working branch (`project.md`) and push it.
2. Only with a GitHub runner:
   - Open the pull request using `.github/pull_request_template.md`. The
     "What changes for users" section is written for the owner.
   - There is one branch, so at most one PR is open. Whatever is pushed
     before the merge becomes part of it: push only finished work, and add
     it to the description.
   - Wait for the `Tests` check. Red: fix and push again; never hand the
     owner a red PR.
3. Tell the owner, in their language, in this order:
   - **What changes for you** — one to three sentences, user perspective.
   - **What is still open** — including anything you decided not to do and why.
   - **What you need from me** — with a runner usually: "Read the
     description and press Merge on <PR link>. The server then tests and
     deploys on its own; the Actions tab shows a green Deploy when it is
     live." Without one: "Tell <mentor> that it can be released."
   No percentages, no "almost done".

## 7. Definition of done, for the owner

A change is done when all of these are true:

- The acceptance criteria of the requirement are covered by tests and the
  tests are green.
- `RELEASE_NOTES.md` has an entry if the owner would notice the change.
- `DECISIONS.md` has an entry if a way of doing things was chosen.
- It is released: merged to `main` and deployed (with a runner: the `Deploy`
  workflow is green).
- The requirement file says `IMPLEMENTED` with the version.
