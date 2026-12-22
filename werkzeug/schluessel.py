"""Erzeugt einmalig die drei Zugangsschlüssel (Mama, Papa, Panel).

Aufruf: python werkzeug/schluessel.py https://nikwall.github.io/eltern-apps/
Schreibt nach .geheim/ und zeigt die Schlüssel nicht an:
  zugang.json  für werkzeug/ea.py
  zugang.txt   Links und Codes für die Handys
  zugang.sql   nur Prüfsummen, einmal im SQL-Editor ausführen
Vorhandene Schlüssel bleiben unangetastet, sonst wären die Handys ausgesperrt.
"""
import hashlib
import json
import pathlib
import secrets
import sys

ORDNER = pathlib.Path(__file__).resolve().parent.parent / ".geheim"
ZEICHEN = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def main():
    adresse = (sys.argv[1] if len(sys.argv) > 1 else "").rstrip("/")
    if not adresse.startswith("https://"):
        sys.exit("Bitte die Adresse der Apps angeben, zum Beispiel https://nikwall.github.io/eltern-apps/")
    ORDNER.mkdir(exist_ok=True)
    datei = ORDNER / "zugang.json"
    if datei.exists():
        zugang = json.loads(datei.read_text(encoding="utf-8"))
    else:
        zugang = {r: "-".join("".join(secrets.choice(ZEICHEN) for _ in range(5)) for _ in range(4)) for r in ("mama", "papa", "panel")}
        datei.write_text(json.dumps(zugang, indent=2), encoding="utf-8")
    zeilen = [f"{r.capitalize()}\n  Link: {adresse}/{r}/#k={s}\n  Code: {s}\n" for r, s in zugang.items()]
    (ORDNER / "zugang.txt").write_text("\n".join(zeilen), encoding="utf-8")
    werte = ",\n  ".join(f"('{r}', '{hashlib.sha256(s.encode()).hexdigest()}')" for r, s in zugang.items())
    (ORDNER / "zugang.sql").write_text(
        "-- Prüfsummen der Zugangsschlüssel, nach datenbank.sql ausführen.\n"
        f"insert into public.ea_zugang (rolle, pruefsumme) values\n  {werte}\n"
        "on conflict (rolle) do update set pruefsumme = excluded.pruefsumme;\n", encoding="utf-8")
    print("Fertig. Links und Codes stehen in .geheim/zugang.txt, die Prüfsummen in .geheim/zugang.sql.")


if __name__ == "__main__":
    main()
