"""
The example pages for .claude/ui.md (T-026): a list page and a form with invented data.

Look at them, for instance after changing the colours in static/app.css:

    cd app && python -m tests.ui_example        # http://127.0.0.1:8001

test_ui.py renders the same pages. Nothing here is copied into the image.
"""
import json
from dataclasses import dataclass, replace
from datetime import date
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from socketserver import ThreadingTCPServer
from urllib.parse import parse_qs, parse_qsl, urlencode, urlsplit

import ui

HERE = Path(__file__).resolve().parent
NAV = [("/", "Heute"), ("/orders", "Aufträge"), ("/customers", "Kunden"), ("/parts", "Teile")]
STATES = [("open", "In Arbeit"), ("ready", "Abholbereit"), ("parts", "Wartet auf Teile"), ("done", "Abgeholt")]
MECHANICS = ["Deniz", "Marlene", "Tom"]
ONLY = {"late": "Nur überfällige", "new": "Nur neue", "changed": "Nur geänderte"}
TODAY = date(2026, 12, 19)
PAGE_SIZE = 8


@dataclass
class Order:
    id: int
    status: str
    name: str
    bike: str
    work: str
    who: str
    due: date
    cents: int
    mark: str = ""
    status_was: str = ""
    date_was: str = ""

    @property
    def late(self) -> bool:
        return self.status == "open" and self.due < TODAY


def sample_orders() -> list[Order]:
    def order(status, name, bike, work, who, day, cents, **change):
        return Order(0, status, name, bike, work, who, date(2026, 12, day), cents, **change)
    orders = [
        order("open", "Petra Lindqvist", "Trekkingrad, blau", "Bremsen hinten schleifen", "Tom", 17, 6400),
        order("open", "Kita Sonnenwiese e. V.", "Lastenrad mit Kinderkiste", "Jahresinspektion, Beleuchtung defekt", "Marlene",
              18, 18950, mark="changed", date_was="Mi., 23.12."),
        order("open", "Alexander von Hohenstein-Bartels", "Rennrad, Carbon", "Schaltung einstellen, Lenkerband erneuern",
              "Deniz", 19, 9200),
        order("open", "Mehmet Aydın", "E-Bike", "Motor meldet Fehler, Diagnose", "Deniz", 19, 7500, mark="new"),
        order("open", "Sophie Krämer", "Kinderrad 20 Zoll", "Platten vorne, Mantel tauschen", "Tom", 21, 3890, mark="new"),
        order("open", "Jonas Wittig", "Mountainbike", "Federgabel warten", "Marlene", 21, 14500),
        order("open", "Claudia Benz", "Hollandrad", "Kette und Ritzel ersetzen", "Tom", 22, 8800),
        order("open", "Ole Janssen", "Gravelbike", "Laufrad zentrieren", "Deniz", 22, 2900),
        order("open", "Familie Okafor", "Tandem", "Bremsen und Schaltung prüfen", "Marlene", 23, 11000),
        order("open", "Rita Schuster", "E-Bike", "Akku lädt nicht, Ladebuchse prüfen", "Deniz", 23, 6000),
        order("open", "Ben Adler", "Faltrad", "Gelenk schmieren, Reifen wechseln", "Tom", 28, 5400),
        order("ready", "Nadine Vogt", "Citybike", "Inspektion", "Marlene", 18, 7900, mark="changed", status_was="In Arbeit"),
        order("ready", "Luis Ferreira", "Rennrad", "Tretlager getauscht", "Deniz", 18, 13480),
        order("ready", "Hannelore Pietsch", "Dreirad", "Sattel und Griffe erneuert", "Tom", 17, 7100),
    ] + [
        order("done", f"{first} Beispiel", "Citybike", "Inspektion", MECHANICS[day % 3], day, 3500 + day * 100)
        for day, first in enumerate(["Marc", "Elif", "Gerd", "Anna", "Pia", "Timo", "Ina", "Uwe", "Lea"], start=3)
    ]
    return [replace(entry, id=number) for number, entry in enumerate(orders, start=1)]


def day_text(day: date) -> str:
    return f"{['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'][day.weekday()]}., {day:%d.%m.}"


def list_page(orders: list[Order], query: str = "") -> str:
    state = {"tab": "open", "only": "", "q": "", "who": "", "page": "1", "open": ""} | dict(parse_qsl(query))

    def address(**change) -> str:
        values = {key: value for key, value in (state | change).items() if value}
        if values.get("page") == "1":
            del values["page"]
        return "/orders" + ("?" + urlencode(values) if values else "")

    def found(entry: Order) -> bool:
        text = f"{entry.name} {entry.bike} {entry.work}".lower()
        return state["q"].lower() in text and state["who"] in ("", entry.who)

    def is_only(entry: Order, only: str) -> bool:
        return entry.late if only == "late" else entry.mark == only

    def count(only: str) -> int:
        return sum(is_only(entry, only) for entry in orders)

    def link(only: str, word: str) -> tuple[str, str]:  # a number opens exactly the entries it counts
        return address(only=only, tab="", q="", who="", page="1", open=""), f"{count(only)} {word}"

    newest_first = not state["only"] and state["tab"] != "open"
    hits = [entry for entry in orders if found(entry)
            and (is_only(entry, state["only"]) if state["only"] else entry.status == state["tab"])]
    hits.sort(key=lambda entry: entry.due, reverse=newest_first)
    pages = max(1, -(-len(hits) // PAGE_SIZE))
    page = min(int(state["page"]), pages)
    rows = [{**vars(entry), "late": entry.late, "date": day_text(entry.due), "open": state["open"] == str(entry.id),
             "amount": f"{entry.cents // 100},{entry.cents % 100:02d} €",
             "address": address(open="" if state["open"] == str(entry.id) else entry.id)}
            for entry in hits[(page - 1) * PAGE_SIZE:page * PAGE_SIZE]]
    return ui.render(
        ui.env.from_string((HERE / "ui_example.html").read_text(encoding="utf-8")), "de",
        nav=NAV, here="/orders", user="Jana Roth", here_exactly=address(), states=STATES, mechanics=MECHANICS,
        urgent=[link("late", "überfällig")] if count("late") else [],
        changes=[link(only, word) for only, word in (("new", "neu"), ("changed", "geändert")) if count(only)],
        tabs=[{"key": key, "label": label, "current": not state["only"] and key == state["tab"],
               "address": address(tab=key, only="", page="1", open=""),
               "count": sum(entry.status == key and found(entry) for entry in orders),
               "changed": any(entry.status == key and entry.mark for entry in orders)} for key, label in STATES],
        tab=state["tab"], only=state["only"], only_label=ONLY.get(state["only"], ""), q=state["q"], who=state["who"],
        no_filter=address(only="", page="1"), no_search=address(q="", who="", page="1"),
        rows=rows, total=f"{len(hits)} {'Auftrag' if len(hits) == 1 else 'Aufträge'}", page=page, pages=pages,
        back=address(page=str(page - 1), open="") if page > 1 else "",
        next=address(page=str(page + 1), open="") if page < pages else "",
        order="Neueste zuerst" if newest_first else "Nächster Termin zuerst", date_label="Fertig" if newest_first else "Termin",
    )


def form_page(name: str = "", work: str = "", error: str = "") -> str:
    return ui.render(ui.env.from_string((HERE / "ui_example_form.html").read_text(encoding="utf-8")), "de",
                     nav=NAV, here="/orders", user="Jana Roth", mechanics=MECHANICS, name=name, work=work, error=error)


class Example(BaseHTTPRequestHandler):
    orders = sample_orders()

    def answer(self, body, kind="text/html; charset=utf-8", status=200, **headers):
        self.send_response(status)
        for key, value in {"Content-Type": kind, **headers}.items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body if isinstance(body, bytes) else body.encode())

    def do_GET(self):
        url = urlsplit(self.path)
        file = ui.STATIC_DIR / Path(url.path).name
        if url.path.startswith("/static/") and file.is_file():
            self.answer(file.read_bytes(), {".css": "text/css", ".js": "text/javascript"}[file.suffix])
        elif url.path == "/orders/arrived":
            self.answer(json.dumps({"count": 1, "text": "1 neuen Auftrag anzeigen"}), "application/json")
        elif url.path == "/orders/new":
            self.answer(form_page())
        elif url.path == "/orders":
            self.answer(list_page(self.orders, url.query))
        else:
            self.answer("", status=303, Location="/orders")

    def do_POST(self):
        data = {key: values[0] for key, values in parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode()).items()}
        if self.path == "/orders/new":
            if not data.get("name"):
                return self.answer(form_page(work=data.get("work", ""), error="Bitte trag ein, für wen der Auftrag ist."))
            self.orders.append(Order(len(self.orders) + 1, "open", data["name"], "", data.get("work", ""), data["who"], TODAY, 0, "new"))
            return self.answer("", status=303, Location="/orders")
        entry = self.orders[int(data["id"]) - 1]
        entry.status, entry.mark, entry.status_was, entry.date_was = data["status"], "", "", ""
        self.answer("", status=303, Location="/orders?" + urlsplit(data["next"]).query)


if __name__ == "__main__":
    ThreadingTCPServer.allow_reuse_address = True
    with ThreadingTCPServer(("127.0.0.1", 8001), Example) as server:  # HTTPServer looks up the host name first, up to 35 s
        print("http://127.0.0.1:8001/orders", flush=True)
        server.serve_forever()
