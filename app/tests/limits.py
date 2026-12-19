"""
EC-001 (.claude/error-classes.md): finds caps on data that nobody explained.

A cap is a number that cuts data off: rows[:50], .limit(100), max_tokens=1000,
"LIMIT 20", String(255). It needs an explanation on the same line or in a
comment line directly above:

    # limit: D-012         wanted by the owner or mentor (or an approved REQ-NNN)
    # no loss: <reason>    nothing is cut off silently

conftest.py runs check_app() at the start of every session. It is not a test,
because --testmon, which the deploy uses, skips tests that only read files.
"""
import ast
import io
import re
import tokenize
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
ROOT = APP_DIR.parent
NOT_APP_CODE = {"tests", "venv", "env", "node_modules"}

CAP_CALLS = {"limit", "fetchmany", "head", "tail", "islice", "shorten",
             "String", "Unicode", "VARCHAR", "CHAR"}
CAP_NAMES = {"limit", "maxlen", "max_length", "max_tokens", "max_output_tokens",
             "max_completion_tokens", "max_results", "max_items", "max_rows",
             "max_chars", "page_size", "per_page"}
CAP_SQL = re.compile(r"\b(?:LIMIT\s+|FETCH\s+(?:FIRST|NEXT)\s+|(?:VAR)?CHAR\s*\(\s*)(?!1\b)\d+")
EXPLANATION = re.compile(r"#.*?\b(?:limit:\s*(?P<ref>(?:D|REQ)-\d+)|no loss:\s*\S)")


def is_cap(node) -> bool:
    """A number above 1 or a CONSTANT. 0 and 1 pick a single item, they cap nothing."""
    if isinstance(node, ast.Constant):
        return type(node.value) is int and node.value > 1
    name = getattr(node, "id", None) or getattr(node, "attr", None)
    return isinstance(name, str) and name.isupper()


def caps_in(expression) -> list:
    """The caps anywhere inside an expression such as Query(50, le=100)."""
    return [node for node in ast.walk(expression) if is_cap(node)]


def caps_of(node) -> list:
    """The parts of this one syntax node that cap data."""
    if isinstance(node, ast.Slice):
        if node.upper is not None:
            return [node.upper] if is_cap(node.upper) else []
        is_tail = isinstance(node.lower, ast.UnaryOp) and isinstance(node.lower.op, ast.USub)
        return [node.lower] if is_tail and is_cap(node.lower.operand) else []
    if isinstance(node, ast.Call):
        name = getattr(node.func, "attr", None) or getattr(node.func, "id", None)
        if isinstance(node.func, ast.Name) and name == "min":
            return [arg for arg in node.args if is_cap(arg)]
        return [cap for arg in node.args for cap in caps_in(arg)] if name in CAP_CALLS else []
    if isinstance(node, ast.keyword):
        return caps_in(node.value) if node.arg in CAP_NAMES else []
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        names = {getattr(t, "id", None) or getattr(t, "attr", None) for t in targets}
        return caps_in(node.value) if node.value and names & CAP_NAMES else []
    if isinstance(node, ast.arguments):
        positional = node.posonlyargs + node.args
        pairs = list(zip(reversed(positional), reversed(node.defaults)))
        pairs += zip(node.kwonlyargs, node.kw_defaults)
        return [cap for arg, default in pairs
                if default is not None and arg.arg in CAP_NAMES for cap in caps_in(default)]
    if isinstance(node, ast.JoinedStr):
        text = "".join(part.value if isinstance(part, ast.Constant) else "{}" for part in node.values)
        return [node] if CAP_SQL.search(text) else []
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node] if CAP_SQL.search(node.value) else []
    return []


def missing_mandate(ref: str, root: Path = ROOT) -> str | None:
    """Why the entry `ref` does not allow a cap, or None if it does."""
    log = root / "DECISIONS.md"
    if not log.exists():  # the app-tests container mounts only app/
        return None
    if ref.startswith("D-"):
        decided = rf"^### {ref}:(?:(?!^### ).)*?^\| \*\*Decided by\*\* \| `?(?:Owner|Mentor)\b"
        if re.search(decided, log.read_text(encoding="utf-8"), re.M | re.S):
            return None
        return f"{ref} is not a decision by the owner or mentor"
    files = (root / "requirements").glob(f"{ref}-*.md")
    if any(re.search(r"^\| \*\*Status\*\* \| `?(?:APPROVED|IMPLEMENTED)\b",
                     file.read_text(encoding="utf-8"), re.M) for file in files):
        return None
    return f"{ref} is not an approved requirement"


def unexplained_caps(source: str, root: Path = ROOT) -> list[tuple[int, str]]:
    """(line, problem) for every line of the source with a cap and no valid explanation."""
    lines = source.split("\n")
    comments = {token.start[0]: token.string
                for token in tokenize.generate_tokens(io.StringIO(source).readline)
                if token.type == tokenize.COMMENT}
    tree = ast.parse(source)
    ignored = set()  # docstrings, and the pieces of an f-string that is checked as a whole
    for node in ast.walk(tree):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            ignored.add(node.value)
        if isinstance(node, ast.JoinedStr):
            ignored.update(node.values)

    problems = {}
    for cap in (cap for node in ast.walk(tree) if node not in ignored for cap in caps_of(node)):
        nearby = [comments.get(number, "") for number in range(cap.lineno, cap.end_lineno + 1)]
        if cap.lineno > 1 and lines[cap.lineno - 2].lstrip().startswith("#"):
            nearby.append(comments.get(cap.lineno - 1, ""))
        found = next(filter(None, map(EXPLANATION.search, nearby)), None)
        if found is None:
            problems[cap.lineno] = "cap without explanation"
        elif found["ref"] and (reason := missing_mandate(found["ref"], root)):
            problems[cap.lineno] = reason
    return sorted(problems.items())


def check_app(app_dir: Path = APP_DIR) -> list[str]:
    """One line per unexplained cap in the Python code under app/."""
    report = []
    for path in sorted(app_dir.rglob("*.py")):
        parts = path.relative_to(app_dir).parts
        if any(part in NOT_APP_CODE or part.startswith(".") for part in parts):
            continue
        source = path.read_text(encoding="utf-8")
        try:
            problems = unexplained_caps(source, app_dir.parent)
        except (SyntaxError, tokenize.TokenError):
            continue  # ruff and test_imports.py report a file that does not parse
        lines = source.split("\n")
        report += [f"app/{'/'.join(parts)}:{number}: {problem}: {lines[number - 1].strip()}"
                   for number, problem in problems]
    return report
