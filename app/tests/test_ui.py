"""The starter look (T-026) keeps the rules of .claude/ui.md that can be measured."""
import re
from html.parser import HTMLParser

import pytest

import strings
import ui
from tests.ui_example import form_page, list_page, sample_orders

CSS = re.sub(r"/\*.*?\*/", "", (ui.STATIC_DIR / "app.css").read_text(encoding="utf-8"), flags=re.S)
TOKEN_BLOCKS = re.findall(r":root \{(.*?)\}", CSS, flags=re.S)
THEMES = {"light": TOKEN_BLOCKS[0], "dark": TOKEN_BLOCKS[0] + TOKEN_BLOCKS[1]}
RULES = re.sub(r":root \{.*?\}", "", CSS, flags=re.S)


class Page(HTMLParser):
    """The tags of a page, and the text inside tags with a class."""
    def __init__(self, html):
        super().__init__()
        self.tags = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def having(self, css_class):
        return [attrs for _, attrs in self.tags if css_class in (attrs.get("class") or "").split()]


def luminance(colour):
    parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    red, green, blue = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize("front, back, minimum", [
    *[(front, back, 4.5) for front in ("ink", "muted", "accent", "critical") for back in ("page", "surface")],
    ("ink", "sunken", 4.5), ("muted", "sunken", 4.5), ("accent", "accent-soft", 4.5), ("on-accent", "accent", 4.5),
    ("changed-ink", "changed-soft", 4.5), ("changed-ink", "surface", 4.5), ("good", "surface", 4.5),
    ("page", "ink", 4.5), ("control", "surface", 3), ("accent", "surface", 3),
])
def test_contrast(theme, front, back, minimum):
    tokens = dict(re.findall(r"--([\w-]+): (#[0-9a-f]{6})", THEMES[theme]))
    light, dark = sorted((luminance(tokens[front]), luminance(tokens[back])), reverse=True)
    assert (light + 0.05) / (dark + 0.05) >= minimum


def test_stylesheet_uses_tokens_and_one_grid():
    assert re.findall(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(", RULES) == []
    assert set(re.findall(r"--\w+(?=: \d+px)", TOKEN_BLOCKS[0])) == {"--xs", "--s", "--m", "--l"}
    assert {size for size in re.findall(r"font-size: ([^;]+);", RULES)} <= {"var(--xs)", "var(--s)", "var(--m)", "var(--l)"}
    assert set(re.findall(r"font-weight: ([^;]+);", RULES)) <= {"400", "var(--strong)"}
    spacing = re.findall(r"(?:margin|padding|gap)[\w-]*: ([^;]+);", RULES)
    off_grid = [px for value in spacing for px in re.findall(r"(\d+)px", value) if int(px) != 2 and int(px) % 4]
    assert off_grid == []


@pytest.mark.parametrize("html", [list_page(sample_orders()), form_page(error="x")], ids=["list", "form"])
def test_pages_carry_no_styles_or_scripts_and_one_main_button(html):
    page = Page(html)
    assert not [attrs for tag, attrs in page.tags if "style" in attrs or tag == "style" or any(k.startswith("on") for k in attrs)]
    assert [attrs["src"].split("?")[0] for tag, attrs in page.tags if tag == "script"] == ["/static/app.js"]
    assert len(page.having("main")) == 1
    labelled = {attrs.get("for") for tag, attrs in page.tags if tag == "label"}
    fields = [a for tag, a in page.tags if tag in ("input", "select", "textarea") and a.get("type") != "hidden"]
    assert fields and all(attrs.get("id") in labelled or "aria-label" in attrs for attrs in fields)


@pytest.mark.parametrize("query, rows, current", [
    ("", 8, ["tab-open"]), ("page=2", 3, ["tab-open"]), ("tab=ready", 3, ["tab-ready"]), ("tab=parts", 0, ["tab-parts"]),
    ("only=late", 2, []), ("only=new", 2, []), ("only=changed", 2, []), ("q=e-bike", 2, ["tab-open"]), ("who=Tom", 4, ["tab-open"]),
])
def test_list_page_shows_what_the_address_says(query, rows, current):
    page = Page(list_page(sample_orders(), query))
    assert len(page.having("row")) == rows
    assert [attrs["id"] for _, attrs in page.tags if "aria-current" in attrs and attrs.get("id")] == current
    assert len(page.having("empty")) == (rows == 0)


def test_numbers_open_exactly_what_they_count():
    html = list_page(sample_orders())
    links = re.findall(r'<a(?: class="urgent")? href="/orders\?([^"]+)" data-swap>(\d+) (?:überfällig|neu|geändert)</a>', html)
    assert len(links) == 3
    for query, number in links:
        assert len(Page(list_page(sample_orders(), query.replace("&amp;", "&"))).having("row")) == int(number)


def test_filters_survive_paging_and_content_is_escaped():
    orders = sample_orders()
    orders[0].name = "<script>alert(1)</script>"
    html = list_page(orders, "tab=done&who=Tom&q=beispiel")
    assert "tab=done&amp;q=beispiel&amp;who=Tom&amp;open=" in html
    assert "<script>alert" not in list_page(orders)


def test_asset_address_follows_the_content():
    assert re.fullmatch(r"/static/app\.css\?v=[0-9a-f]{10}", ui.asset("app.css"))
    assert ui.asset("app.css") != ui.asset("app.js")


def test_every_text_of_the_blocks_exists_in_both_languages():
    used = set()
    for template in (ui.APP_DIR / "templates").glob("*.html"):
        used |= set(re.findall(r"""\bt\(["'](\w+)["'][,)]""", template.read_text(encoding="utf-8")))
    used |= {"ui_new", "ui_changed"}  # composed in the macro `mark`
    assert len(used) > 5 and all({"de", "en"} <= strings.TEXTS.get(key, {}).keys() for key in used)
