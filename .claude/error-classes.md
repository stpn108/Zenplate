# Error Classes

Kinds of mistakes that are ruled out for good, instead of being fixed one by
one. Binding in both modes. Read the list before writing code. How a class
gets on the list, and that it needs the user's yes: `CLAUDE.md` Rule 15.

The entry is the record of the decision; it needs no second one in
`DECISIONS.md`.

## Entry format

```markdown
## EC-NNN: <name>

**Decided by:** Owner, YYYY-MM-DD: "their words"
**What goes wrong:** …
**Rule:** …
**Check:** the test that fails, or "none: <why it cannot be automated>"
```

Ids are sequential and never reused.

---

## EC-001: Silent data loss through arbitrary caps

**Decided by:** Owner, 2026-12-19: "Stiller Datenverlust durch willkürliche
Obergrenzen […], also Grenzwerte, die einfach gesetzt und nie begründet
wurden. Vor allem stillschweigend von Claude, ohne dass es dafür einen
Auftrag gab"

**What goes wrong:** Code keeps only part of the data because somebody typed
a number: `rows[:50]`, `.limit(100)`, `max_tokens=1000`,
`def export(limit=500)`, only the first page of an API. Nobody asked for the
number and nothing reports the rest. It passes every test with ten rows and
loses data in production. Also known as silent truncation.

**Rule:** `CLAUDE.md` Rule 14.

**Check:** `app/tests/limits.py` scans the Python code in `app/` at the start
of every pytest session and stops it when a cap has no explanation. The
explanation stands on the same line or in a comment line directly above:

```python
rows = query.limit(20)          # limit: D-012
day = timestamp.isoformat()[:10]  # no loss: date part of an ISO timestamp
```

- `# limit: D-NNN` or `# limit: REQ-NNN`: a wanted cap (`CLAUDE.md` Rule 14, point 2). The entry
  must exist and be decided by the owner or mentor, or be approved.
- `# no loss: <reason>`: nothing is cut off silently, e.g. "loops until
  next_cursor is empty" or "raises when exceeded". Never use it to get a
  real cap past the check.

The check does not see templates, JavaScript, `scripts/`, `.sql` files or a
number that reaches the cap through a differently named variable. The rule
applies there all the same.
