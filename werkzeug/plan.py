"""Dein Plan am Laptop: öffnet die Seite und speichert, was du verschiebst und ablehnst.

  python werkzeug/plan.py            startet und öffnet http://localhost:8822/plan/
  python werkzeug/plan.py --ohne-browser [--port 8822]

Erreichbar ist es nur von diesem Laptop aus. In die Apps geht erst etwas, wenn du auf „In die Apps schicken“ tippst.
"""
import datetime
import functools
import http.server
import json
import pathlib
import sys
import threading
import webbrowser

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import inhalte as IN  # noqa: E402
import rueckkanal  # noqa: E402

SPERRE = threading.Lock()
OEFFENTLICH = ("app", "bilder", "brigitte", "inhalte", "martin", "plan")


def zustand():
    D, L = IN.lesen(), IN.lokal()
    try:
        offen = IN.ungesendet()
    except (IN.Fehler, OSError):
        offen = bool(L["offen"])
    return {"inhalte": D, "heute": IN.heute(), "gruende": [{k: v for k, v in g.items() if k != "beitrag"} for g in reversed(L["gruende"][-40:])],
            "offen": L["offen"], "ungesendet": offen, "entfernt": IN._json(IN.LOKAL / "entfernt.json", [])}


def handeln(a):
    D, L = IN.lesen(), IN.lokal()
    if a["art"] == "schieben":
        r, von, nach = a["rubrik"], a["von"], a["nach"]
        if r not in IN.FELDER or not all(IN.ISO.match(t) and t > IN.heute() for t in (von, nach)):
            raise IN.Fehler("Das lässt sich nicht verschieben")
        IN.schieben(D, r, von, nach)
        i = D["plan"][nach][r]
        L["offen"].append({"id": i, "was": "verschoben"})
    elif a["art"] == "ablehnen":
        i, weil = a["id"], "; ".join(str(x).strip() for x in a["gruende"] if str(x).strip())[:400]
        if i not in D["beitraege"]:
            raise IN.Fehler("Den Beitrag gibt es nicht mehr")
        if not weil:
            raise IN.Fehler("Ohne Grund lerne ich nichts daraus")
        b, neu = IN.ablehnen(D, i, a["tag"])
        L["gruende"].append({"zeit": datetime.datetime.now().isoformat(timespec="minutes"), "id": i, "rubrik": b["rubrik"], "titel": b["titel"],
                             "weil": weil, "tag": a["tag"], "ersatz": neu, "beitrag": b})
        L["offen"].append({"id": neu, "was": "neu"})
    else:
        raise IN.Fehler("Unbekannte Aktion")
    IN.schreiben(D)
    IN.lokal_schreiben(L)


class Seite(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def antwort(self, daten, code=200):
        t = json.dumps(daten, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(t)))
        self.end_headers()
        self.wfile.write(t)

    def von_hier(self):
        """Nur die eigene Seite darf etwas ändern, keine fremde Webseite im selben Browser."""
        hier = {f"localhost:{self.server.server_port}", f"127.0.0.1:{self.server.server_port}"}
        return self.headers.get("Host") in hier and self.headers.get("Origin", "http://" + self.headers["Host"]).removeprefix("http://") in hier

    def do_GET(self):
        weg = self.path.split("?")[0]
        if weg == "/api/zustand":
            if not self.von_hier():
                return self.antwort({"fehler": "Nein"}, 403)
            return self.antwort(zustand())
        if weg == "/":
            self.send_response(302)
            self.send_header("Location", "/plan/")
            return self.end_headers()
        teile = pathlib.Path(self.translate_path(self.path)).relative_to(IN.WURZEL).parts
        if not teile or teile[0].lower() not in OEFFENTLICH:
            return self.send_error(404)
        super().do_GET()

    def do_HEAD(self):
        self.send_error(405)

    def do_POST(self):
        if not self.von_hier() or self.headers.get("Content-Type") != "application/json":
            return self.antwort({"fehler": "Nein"}, 403)
        try:
            a = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 20000)))
            with SPERRE:
                if self.path == "/api/aendern":
                    handeln(a)
                    self.antwort(zustand())
                elif self.path == "/api/senden":
                    n = len(IN.lokal()["offen"])  # Titel und Gründe bleiben auf dem Laptop, die Nachricht ist öffentlich
                    meldung = IN.senden(f"Plan: {n} {'Änderung' if n == 1 else 'Änderungen'}")
                    self.antwort({**zustand(), "meldung": meldung})
                else:
                    self.antwort({"fehler": "Unbekannt"}, 404)
        except IN.Fehler as f:
            self.antwort({"fehler": str(f)}, 400)
        except Exception as f:  # der Plan soll den Grund zeigen, nicht hängen
            self.antwort({"fehler": f"{type(f).__name__}: {f}"}, 500)


def nachsehen():
    try:
        rueckkanal.holen()
    except Exception as f:  # ohne Netz bleibt der letzte Stand
        print("Rückkanal nicht erreichbar:", f)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8822
    adresse = f"http://localhost:{port}/plan/"
    try:
        s = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Seite, directory=str(IN.WURZEL)))
    except OSError:
        print("Der Plan läuft schon:", adresse)
        s = None
    if "--ohne-browser" not in sys.argv:
        webbrowser.open(adresse)
    if s:
        threading.Thread(target=nachsehen, daemon=True).start()
        print("Plan offen:", adresse, "- dieses Fenster offen lassen, zum Beenden schließen.")
        s.serve_forever()


if __name__ == "__main__":
    main()
