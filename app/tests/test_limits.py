"""EC-001: the check that stops the session on an unexplained cap (limits.py)."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests.limits import check_app, unexplained_caps

DECISIONS = """### D-001: Ten rows (FINAL)

| | |
|---|---|
| **Decided by** | Owner, 2026-12-19: "ten are enough" |

### D-002: Twenty rows (TENTATIVE)

| | |
|---|---|
| **Decided by** | Claude, not yet confirmed |
"""


@pytest.fixture
def project(tmp_path):
    """A project root with one decision by the owner, one by Claude, and two requirements."""
    (tmp_path / "DECISIONS.md").write_text(DECISIONS, encoding="utf-8")
    (tmp_path / "requirements").mkdir()
    (tmp_path / "requirements" / "REQ-001-export.md").write_text("| **Status** | APPROVED |\n", encoding="utf-8")
    (tmp_path / "requirements" / "REQ-002-report.md").write_text("| **Status** | DRAFT |\n", encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize("source", [
    "x = rows[:50]",
    "x = rows[0:50]",
    "x = rows[-50:]",
    "x = rows[:MAX_ROWS]",
    "x = rows[:config.MAX_ROWS]",
    "q = query.order_by(a).limit(100)",
    "q = query.limit(PAGE * 2)",
    "x = cursor.fetchmany(500)",
    "x = islice(rows, 10)",
    "x = min(len(rows), 100)",
    "c = Column(String(255))",
    "r = client.create(max_tokens=1000)",
    "q = deque(maxlen=20)",
    "limit = 50",
    "limit: int = 50",
    "limit = request.args.get('limit', 50)",
    "def export(rows, limit=500): pass",
    "def export(rows, *, page_size=500): pass",
    "def items(limit: int = Query(50, le=100)): pass",
    "conn.execute('SELECT * FROM t LIMIT 20')",
    "conn.execute(f'SELECT * FROM {t} LIMIT 20')",
    "conn.execute('CREATE TABLE t (name VARCHAR(64))')",
])
def test_unexplained_cap_is_found(source):
    assert unexplained_caps(source) == [(1, "cap without explanation")]


@pytest.mark.parametrize("source", [
    "x = rows[:]",
    "x = rows[1:]",
    "x = text[:-1]",
    "x = text[len(prefix):]",
    "x = [text[i:i + 4096] for i in range(0, len(text), 4096)]",
    "q = query.order_by(a).limit(1)",
    "q = query.limit(limit)",
    "x = min(a, b)",
    "x = min(probability, 0.5)",
    "c = Column(Text)",
    "def export(rows, limit=None): pass",
    "conn.execute('SELECT * FROM t LIMIT :n', {'n': n})",
    "def f():\n    'Sends LIMIT 20 to the database.'",
    "retries = 3",
])
def test_code_without_cap_is_not_reported(source):
    assert unexplained_caps(source) == []


@pytest.mark.parametrize("source", [
    "x = rows[:10]  # limit: D-001",
    "x = rows[:10]  # limit: REQ-001",
    "# limit: D-001\nx = rows[:10]",
    "x = stamp[:10]  # no loss: date part of an ISO timestamp",
    "conn.execute('''\n  SELECT * FROM t LIMIT 10\n''')  # limit: D-001",
])
def test_explained_cap_passes(project, source):
    assert unexplained_caps(source, project) == []


@pytest.mark.parametrize("source, problem", [
    ("x = rows[:20]  # limit: D-002", "D-002 is not a decision by the owner or mentor"),
    ("x = rows[:20]  # limit: D-099", "D-099 is not a decision by the owner or mentor"),
    ("x = rows[:20]  # limit: REQ-002", "REQ-002 is not an approved requirement"),
    ("x = rows[:20]  # limit: seemed reasonable", "cap without explanation"),
    ("x = rows[:20]  # no loss:", "cap without explanation"),
], ids=["claudes-own-decision", "unknown-decision", "draft-requirement", "no-reference", "no-reason"])
def test_explanation_without_mandate_is_rejected(project, source, problem):
    assert unexplained_caps(source, project) == [(1, problem)]


def test_comment_behind_the_previous_line_does_not_explain_the_next_one():
    source = "a = stamp[:10]  # no loss: date part\nb = rows[:50]"
    assert unexplained_caps(source) == [(2, "cap without explanation")]


def test_check_app_covers_packages_but_not_tests_or_libraries(tmp_path):
    app = tmp_path / "app"
    for folder in (app, app / "services", app / "tests", app / ".venv"):
        folder.mkdir()
        (folder / "report.py").write_text("x = rows[:50]\n", encoding="utf-8")
    assert check_app(app) == [
        "app/report.py:1: cap without explanation: x = rows[:50]",
        "app/services/report.py:1: cap without explanation: x = rows[:50]",
    ]


@pytest.mark.parametrize("workers", [[], ["-n", "2"]], ids=["one-process", "xdist"])
def test_session_stops_on_an_unexplained_cap_even_with_testmon(tmp_path, workers):
    # Bug: --testmon skipped the first version of this check, which was a normal test.
    here = Path(__file__).parent
    app = tmp_path / "app"
    (app / "tests").mkdir(parents=True)
    for name in ("__init__.py", "conftest.py", "limits.py"):
        shutil.copy(here / name, app / "tests" / name)
    shutil.copy(here.parent / "database.py", app)
    (app / "tests" / "test_ok.py").write_text("def test_ok():\n    pass\n", encoding="utf-8")
    report = app / "report.py"
    command = [sys.executable, "-m", "pytest", "--testmon", *workers]

    report.write_text("def top(rows):\n    return rows\n", encoding="utf-8")
    clean = subprocess.run(command, cwd=app, capture_output=True, text=True)
    report.write_text("def top(rows):\n    return rows[:50]\n", encoding="utf-8")
    capped = subprocess.run(command, cwd=app, capture_output=True, text=True)

    assert clean.returncode == 0, clean.stdout + clean.stderr
    assert capped.returncode == 1, capped.stdout + capped.stderr
    assert "app/report.py:2: cap without explanation" in capped.stdout + capped.stderr
