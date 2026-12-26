# User Interface Rules

These rules bind every change that renders something a person looks at
(T-025). "It works" is not the standard: a page is done when it is clear,
pleasant to look at and quick to use. The quotes are the owner's, from the
projects built on this template.

## Starting point

Every page starts from the look that comes with the template (T-026). Copy the
nearest example, then change the content, not the appearance.

| File | What it is |
|---|---|
| `app/static/app.css` | The whole look. Colours, sizes and the weight are tokens at the top; a project changes `--accent`, `--on-accent` and `--accent-soft`, in the light and the dark block. |
| `app/templates/base.html` | The frame: top bar, areas, content, short messages. |
| `app/templates/_ui.html` | Blocks: `news`, `tabs`, `mark`, `filter_on`, `pager`, `empty`, `field`, `without_script`. |
| `app/static/app.js` | Comfort on top: `data-swap` (link or filter form without a page load), `data-save` (saves on change, with undo), `data-watch` (says that something arrived). |
| `app/ui.py` | `render(template, lang, …)` returns the finished page. |
| `app/tests/ui_example.html`, `ui_example_form.html` | A list page with tabs, search, marks, details and pages; a form with an error. |

See the examples with `cd app && python -m tests.ui_example`. With FastAPI
(needs `fastapi` and `uvicorn`):

```python
app.mount("/static", StaticFiles(directory=ui.STATIC_DIR))

@app.get("/orders", response_class=HTMLResponse)
def orders(...):
    return ui.render("orders.html", lang, nav=NAV, here="/orders", ...)
```

- A `data-save` form answers with a redirect (303) back to the same page. If
  the project protects its forms with a token, it stands in there like in any
  other form.
- The examples carry their texts in the page to stay readable. In the app every
  text comes from `strings.py` through `t("key")` (`code-patterns.md`).
- Something the blocks lack goes into `app.css` and `_ui.html`, built from the
  tokens. No second stylesheet, no `style` attributes, no scripts in a page.
- Not included, because it depends on the project: the web server, the login,
  and remembering when somebody was last there (rule 6).
- `tests/test_ui.py` checks contrast, sizes, spacing and the blocks. Whether a
  page is clear, only looking at it can tell.

## Order of work

1. **Write down the question the page answers and what the reader does
   next.** No answer, no page.
2. **List the content and split it** into pages and tabs (rule 2) before any
   HTML exists. Name the split to the owner in the requirement.
3. **Build with realistic data**: long names, zero entries, 200 entries, a
   missing value.
4. **Look at it, as a step of its own.** Open the page in a browser, take a
   screenshot at 1280 px and at 390 px width (and in dark mode, if there is
   one), and check it against the ten rules. Fix, look again. Reading the HTML
   does not count. Without a browser in the session, say that the look is
   unchecked.
5. **Show the owner the screenshot** together with the report.

## The ten rules

### 1. One question per page, the answer on top

- The page leads with what its name promises. "Wenn ich auf Thesen klicke,
  muss ich die Thesen sehen."
- Order: what needs attention, then the content, then background.
- Every element helps a decision or goes. No wall of figures.

### 2. Tabs and pages instead of one long page

- Several lists or views of **one** subject: tabs. Different subjects: pages
  of their own. Never stack a second list below the first. "Das ist einfach
  eine riesenlange Seite und die wird unübersichtlich."
- Two to six tabs, labels of one or two words, each with its count
  ("Offen 12"). The most important tab comes first and is open.
- Every tab has its own URL, so back, reload and sharing a link work. A
  selected tab looks selected.
- No tabs inside tabs. Content that has to be compared stays on one page.

### 3. Hierarchy at first glance

- Values live as CSS variables in one stylesheet; templates carry no styles.
- At most four font sizes, two weights. Spacing is 2 px or a multiple of
  4 px. Related things stand close together, unrelated ones have visible space
  between them.
- One accent colour for links, the active tab and the main button. All other
  colour carries a meaning: good, warning, critical, changed.
- One main button per view.

### 4. The right form for the content

- Records to compare: a table. One thing with several properties: a card. A
  development over time: a chart. No grid of equal cards for a list.
- First column is a name a person recognises, never an internal id. Numbers
  right-aligned with tabular figures. The header stays visible.
- The order is visible and makes sense: "Die Auflistung ist ziemlich random"
  must not happen. Sorting and filters that help stand above the list, an
  active filter is recognisable and can be removed with one click.
- Dense is fine, crowded is not: fewer lines and boxes, more alignment.

### 5. Details on demand

- The overview shows what is needed to decide. The rest is one click away.
- Something folded says what is inside and how much: "Labels anzeigen ·
  Technik 62".
- Search has its own place, not between menu items, and suggests while typing.

### 6. Changes are visible

- What is new or changed since the last visit (or the last run) carries a
  mark in the colour reserved for it **and a word**: "neu", "geändert". A
  changed value shows the old one below it: "war Offen". "Es ist schwer, Track
  zu halten, was sich geändert hat."
- The page sums it up on top: "Seit gestern 17:40: 3 neu, 2 geändert", each
  number a link. A tab with changes carries the mark as well.
- A visit ends after 30 minutes without a request; the marks stay while
  reading. On the first visit nothing is marked.
- Data that arrives while the page is open never moves what the reader looks
  at: "2 neue Einträge anzeigen" instead of jumping rows. Scroll position,
  filters, open rows and typed text survive every update.

### 7. Every action answers at once

- The effect shows within 0.1 s. Longer than 1 s: a busy state. Longer than
  10 s: progress with a way to leave or cancel.
- A tap acts. Selects and single fields save themselves and say "Gespeichert".
  A save button only where the input cannot do without one.
- Undo beats "Are you sure?". Ask first only for what cannot be undone, and
  name it: "Auftrag 4711 löschen".
- A button says what happens ("Einladung senden"), never "OK" or "Submit".

### 8. Everything leads on

- A number links to exactly the entries it counts, with the filter set.
- Back returns to the same tab, filter, page and position.
- Long lists show the total, "Seite 2 von 5", back and next. Nothing is
  silently cut (EC-001).
- Navigation looks the same on every page and shows where the reader is.
  Settings such as language or theme do not look like menu items.

### 9. No blank spots, no riddles

- Every list has four states: filled, empty, loading, failed. Empty says what
  belongs here and offers the action that fills it. Failed says what happened
  and what to do, without a stack trace.
- A scale, level or colour the project invented is explained where it is used.
- Words from `.claude/glossary.md`, no internal names. Every figure says as of
  when it is true.

### 10. Usable for everyone, on every screen

- Text contrast at least 4.5:1 (large text 3:1), borders and icons that matter
  3:1. Colour is never the only sign.
- Everything works by keyboard, with a visible focus. Targets at least
  24 × 24 px, on a phone 44 × 44 px.
- From 360 px width without sideways scrolling of the page. Menus and tables
  are tried on the phone width, not assumed.

## What makes a page look generated

Every visual element needs a reason. These have none and stay out: gradients
and glow, cards inside cards, a border around everything, emojis as icons or in
headings, a row of big-number tiles nobody asked for, a green "online" dot
that never changes, marketing words, and sentences that explain the code or
repeat the request to the reader ("Diese Liste aktualisiert sich automatisch").

## Technique

Server-rendered pages, one stylesheet, one small script of the project's own
that adds comfort (saving in the background, tabs without a reload). Links and
forms work without it. A frontend framework needs a decision
(`architecture.md` §5).

## Sources

Read on 2026-12-19. Rules 1, 4, 5 and the calm updates in 6 follow the dashboard
trends of 2026, the rest has been stable for years. Blogs are opinion, the
others are research or standards.

- NN/g: [State of UX 2026](https://www.nngroup.com/articles/state-of-ux-2026/),
  [Ten usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/),
  [Tabs, used right](https://www.nngroup.com/articles/tabs-used-right/),
  [Data tables](https://www.nngroup.com/articles/data-tables/),
  [Visual design principles](https://www.nngroup.com/articles/principles-visual-design/),
  [Response times](https://www.nngroup.com/articles/website-response-times/)
- W3C: [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
- GOV.UK Design System: [Tabs](https://design-system.service.gov.uk/components/tabs/)
- Blogs: [Dashboard trends 2026](https://uxmagic.ai/blog/dashboard-ui-trends-2026),
  [B2B SaaS design trends](https://uxstudioteam.com/ux-blog/b2b-saas-design-trends),
  [Generated-looking interfaces](https://yage.ai/share/llm-ui-smells-two-step-audit-en-20261212.html)
