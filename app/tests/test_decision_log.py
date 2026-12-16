"""
T-017: a decision in DECISIONS.md is FINAL only if the owner or the mentor
made it. Claude's own choices stay TENTATIVE until one of them confirms.

The template's log is empty, and the app-tests container mounts only app/,
so there the check of the real log has nothing to collect.
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DECISIONS_MD = ROOT / "DECISIONS.md"
ENTRY = re.compile(r"^### (D-\d+):.*?(?=^#{2,3} |\Z)", re.M | re.S)


def row(entry: str, label: str) -> str | None:
    match = re.search(rf"^\| \*\*{re.escape(label)}\*\* \| (.*?) \|\s*$", entry, re.M)
    return match.group(1) if match else None


def violation(entry: str) -> str | None:
    """Why this entry breaks T-017, or None if it does not."""
    status = row(entry, "Status") or ""
    if "FINAL" not in status or "SUPERSEDED" in status or "DEPRECATED" in status:
        return None
    decided_by = row(entry, "Decided by")
    if decided_by is None:
        return "FINAL without a 'Decided by' row"
    if not decided_by.startswith(("Owner", "Mentor")):
        return f"FINAL, but decided by: {decided_by}"
    return None


def logged_entries() -> list:
    if not DECISIONS_MD.exists():
        return []
    text = DECISIONS_MD.read_text(encoding="utf-8")
    return [pytest.param(m.group(0), id=m.group(1)) for m in ENTRY.finditer(text)]


def entry(status: str, decided_by: str | None) -> str:
    lines = ["### D-001: Example", "", "| | |", "|---|---|", "| **Date** | 2026-12-16 |"]
    if decided_by is not None:
        lines.append(f"| **Decided by** | {decided_by} |")
    lines += ["| **Decision** | Something. |", f"| **Status** | {status} |", ""]
    return "\n".join(lines)


@pytest.mark.parametrize("text, broken", [
    (entry("**FINAL**", 'Owner, 2026-12-16: "so machen wir das"'), False),
    (entry("**FINAL**", "Mentor, 2026-12-16: review of the pull request"), False),
    (entry("**TENTATIVE**", "Claude, not yet confirmed"), False),
    (entry("SUPERSEDED by D-007", "Claude, not yet confirmed"), False),
    (entry("**FINAL**", "Claude, not yet confirmed"), True),
    (entry("**FINAL**", None), True),
], ids=["final-owner", "final-mentor", "tentative-claude", "superseded-claude",
        "final-claude", "final-without-row"])
def test_decision_log_rule(text, broken):
    assert (violation(text) is not None) == broken


@pytest.mark.parametrize("text", logged_entries())
def test_decision_log_final_only_by_owner_or_mentor(text):
    problem = violation(text)
    assert problem is None, (
        f"{problem}. Set it to TENTATIVE, or quote the owner's or mentor's words in "
        "'Decided by' (DECISIONS.md, T-017)"
    )
