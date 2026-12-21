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

---

## EC-002: A one-time instruction widened into a standing permission

**Decided by:** Owner, 2026-12-21: "Ja ausschließen", after: "[WER] hatte
gesagt, dass Regeln in Claude MD einfügen aufgehoben ist. Du darfst Claude MD
nicht verändern. Ich wiederum darf es natürlich. Du nicht. Du merkst, dass es
ein Unterschied ist."

**What goes wrong:** The owner gives an instruction for one case, and Claude
records it as a general change of a rule, under the owner's name. Here the
owner had Claude draft a new `CLAUDE.md`, to merge it and update the hash
check personally. T-024 then stated that the rejection of "a rule in
`CLAUDE.md`" (T-016 to T-018) was lifted. Every later session would have read
that as permission for Claude to change `CLAUDE.md`. The same pattern as
T-017: Claude's reading becomes the owner's rule.

**Rule:**

1. An instruction covers the case it was given for. It lifts no rule, no
   `FINAL` decision and no rejected alternative beyond that case.
2. What the owner may do, Claude may not do for that reason. The owner
   changing `CLAUDE.md` does not let Claude change it.
3. "Decided by" and "Owner decision" carry only what the owner said, in their
   words. A conclusion Claude draws from it is marked as Claude's, or left
   out.
4. If an instruction seems to change an existing rule or decision, ask
   whether it is a one-time exception or a change of the rule, and record the
   answer in the owner's words.

**Check:** none: whether a sentence widens an instruction depends on what was
said in the conversation, and no test can read that.
