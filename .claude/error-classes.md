# Error Classes

Kinds of mistakes that are ruled out for good, instead of being fixed one by
one. Binding in both modes. Read the list before writing code.

## How a class gets on the list

Trigger: Claude did something nobody asked for, and the user objects,
undoes it or is visibly annoyed ("why did you …", "I never asked for that").

1. Fix or undo the case at hand.
2. Name the class in one sentence, in the user's language: the kind of
   mistake, not the single incident.
3. Ask: **"Soll ich diese Fehlerklasse generell ausschließen?"** /
   "Should I rule out this class of error for good?"
4. **Yes**: add an entry below with the user's words, search the project for
   other cases and report them, and add an automatic check wherever one can
   be written. Say that it is recorded, and where.
5. **No, or no answer**: record nothing, and do not ask again about the same
   incident.

Never record a class without that yes: not here, not in another rule file,
not in Claude's own memory. The entry is the record of the decision; it
needs no second one in `DECISIONS.md`.

### Entry format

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

**Rule:**

1. **No cap nobody asked for.** Process, store, return and show everything.
   Not "to be safe", not "for performance", not in prompts, logs, exports or
   one-off scripts. If a cap seems necessary, ask first and give the
   measurement that shows it.
2. **A wanted cap is on record**: in an approved requirement or a decision
   by the owner or mentor, with the number and the reason.
3. **No cap is silent**, not even a wanted one. What exceeds it is rejected
   with an error, delivered in further pages, or reported to whoever sees the
   result ("50 of 1,312 shown"). A log line nobody reads is not a report.
4. **Limits of other systems** (message length, page size, context window)
   are handled by splitting or by looping to the end, never by cutting. A
   model answer that stopped at the token limit is a failed call.
5. **The same holds for Claude's own work.** If only part of the files, rows
   or findings was read, checked or listed, say which part.

**Check:** `app/tests/limits.py` scans the Python code in `app/` at the start
of every pytest session and stops it when a cap has no explanation. The
explanation stands on the same line or in a comment line directly above:

```python
rows = query.limit(20)          # limit: D-012
day = timestamp.isoformat()[:10]  # no loss: date part of an ISO timestamp
```

- `# limit: D-NNN` or `# limit: REQ-NNN`: a wanted cap (rule 2). The entry
  must exist and be decided by the owner or mentor, or be approved.
- `# no loss: <reason>`: nothing is cut off silently, e.g. "loops until
  next_cursor is empty" or "raises when exceeded". Never use it to get a
  real cap past the check.

The check does not see templates, JavaScript, `scripts/`, `.sql` files or a
number that reaches the cap through a differently named variable. The rule
applies there all the same.
