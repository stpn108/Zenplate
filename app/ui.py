"""
Rendering of the pages (T-026). Rules for what is on them: .claude/ui.md.

    html = ui.render("orders.html", lang, nav=NAV, here="/orders", user="Jana", ...)

Works with any web framework: it returns text, and the files under STATIC_DIR
are served at /static.
"""
import hashlib
from functools import cache, partial
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from strings import get_text

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"


@cache
def asset(name: str) -> str:
    """URL of a static file with a digest of its content, so a deploy reaches browsers that cached the old file."""
    return f"/static/{name}?v={hashlib.sha256((STATIC_DIR / name).read_bytes()).hexdigest()[:10]}"  # no loss: cache key


env = Environment(
    loader=FileSystemLoader(APP_DIR / "templates"), autoescape=True, undefined=StrictUndefined,
    trim_blocks=True, lstrip_blocks=True,
)
env.globals["asset"] = asset


def render(template, lang: str, **context) -> str:
    """`template` is a file name under templates/. In it, t("key", …) is get_text in the reader's language."""
    return env.get_or_select_template(template).render(lang=lang, t=partial(get_text, lang=lang), **context)
