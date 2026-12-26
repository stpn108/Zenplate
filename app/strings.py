"""
Internationalisation (i18n) — all user-facing strings.

Usage:
    from strings import get_text
    msg = get_text("welcome", lang, name=user_name)

Add new keys as needed. Every key must have at least "de" and "en".
"""

TEXTS = {
    "welcome": {
        "de": "Willkommen, {name}!",
        "en": "Welcome, {name}!",
    },
    "error_generic": {
        "de": "Ein Fehler ist aufgetreten. Bitte versuche es erneut.",
        "en": "An error occurred. Please try again.",
    },
    "app_name": {"de": "Zenplate", "en": "Zenplate"},
    # --- Building blocks of every page (templates/base.html, templates/_ui.html) ---
    "ui_areas": {"de": "Bereiche", "en": "Areas"},
    "ui_since": {"de": "Seit {time}:", "en": "Since {time}:"},
    "ui_new": {"de": "neu", "en": "new"},
    "ui_changed": {"de": "geändert", "en": "changed"},
    "ui_has_changes": {"de": "mit Änderungen", "en": "has changes"},
    "ui_remove_filter": {"de": "Filter entfernen", "en": "remove filter"},
    "ui_page_of": {"de": "Seite {page} von {pages}", "en": "page {page} of {pages}"},
    "ui_back": {"de": "Zurück", "en": "Back"},
    "ui_next": {"de": "Weiter", "en": "Next"},
    "ui_apply": {"de": "Anwenden", "en": "Apply"},
    "ui_save": {"de": "Speichern", "en": "Save"},
    "ui_saved": {"de": "Gespeichert", "en": "Saved"},
    "ui_undo": {"de": "Rückgängig", "en": "Undo"},
    "ui_save_failed": {
        "de": "Nicht gespeichert. Bitte versuche es noch einmal.",
        "en": "Not saved. Please try again.",
    },
}


def get_text(key: str, lang: str = "de", **kwargs) -> str:
    """
    Returns the localised string for *key* in *lang*.
    Falls back to 'en', then returns the key itself.
    """
    entry = TEXTS.get(key)
    if not entry:
        return key
    text = entry.get(lang, entry.get("en", key))
    if kwargs:
        try:
            return text.format(**kwargs)
        except KeyError:
            return text
    return text
