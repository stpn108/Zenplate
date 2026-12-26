"""
T-016: after onboarding, README.md, .env.example and the name in strings.py
describe the project, not the Zenplate template.

Skipped while .claude/project.md still carries the onboarding banner (the
template itself) and in the app-tests container, which mounts only app/.
"""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PROJECT_MD = ROOT / ".claude" / "project.md"


def onboarding_done() -> bool:
    return PROJECT_MD.exists() and "ONBOARDING NOT DONE" not in PROJECT_MD.read_text(encoding="utf-8")


@pytest.mark.skipif(not onboarding_done(), reason="template itself, or repository root not mounted")
@pytest.mark.parametrize("filename, template_line", [
    ("README.md", "# Zenplate"),
    (".env.example", "COMPOSE_PROJECT_NAME=zenplate"),
    ("app/strings.py", '"app_name": {"de": "Zenplate", "en": "Zenplate"},'),
])
def test_template_identity_replaced_after_onboarding(filename, template_line):
    lines = [line.strip() for line in (ROOT / filename).read_text(encoding="utf-8").splitlines()]
    assert template_line not in lines, (
        f"{filename} still contains '{template_line}': replace the template's identity "
        "as described in .claude/skills/onboarding/SKILL.md §3 (T-016)"
    )
