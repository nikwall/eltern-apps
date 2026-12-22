"""Verbindung der Laptop-Aufgabe zur Datenbank der Eltern-Apps. Nur Standardbibliothek.

  python werkzeug/ea.py stand                 was fehlt, offene Aufträge, offene Wünsche, Einstellungen
  python werkzeug/ea.py eintragen datei.json  Inhalte prüfen und ablegen
  python werkzeug/ea.py auftrag ID fehler "Grund"

datei.json: [{"app", "rubrik", "tag", "inhalt", "auftrag": ID oder weglassen}, ...]

Regeln, die hier fest eingebaut sind:
- Was Niklas geschrieben oder freigegeben hat, wird nie überschrieben.
- Ein Gruß ist immer nur ein Entwurf, denn er trägt seinen Namen.
- Alles andere wird nur dann sofort sichtbar, wenn er das für die App eingeschaltet hat.
"""
import datetime
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request

WURZEL = pathlib.Path(__file__).resolve().parent.parent
RUBRIKEN = {"mama": ("gruss", "region"), "papa": ("raetsel", "gruss")}
VORLAUF = 7
FELDER = {
    "gruss": {"bild": 40, "bildtext": 200, "text": 2000, "von": 80},
    "raetsel": {"frage": 1500, "auswahl": None, "loesung": 400, "tipp": 400, "erklaerung": 1500},
    "tipp": {"titel": 120, "wann": 120, "ort": 120, "text": 500, "link": 500},
}


def ruf(name, **werte):
    konfig = (WURZEL / "gemeinsam/konfig.js").read_text(encoding="utf-8")
    basis = os.environ.get("EA_DATENBANK") or re.search(r'DATENBANK = "([^"]+)"', konfig).group(1)
    offen = re.search(r'OEFFENTLICH = "([^"]+)"', konfig).group(1)
    geheim = json.loads((pathlib.Path(os.environ.get("EA_GEHEIM") or WURZEL / ".geheim") / "zugang.json").read_text(encoding="utf-8"))["panel"]
    anfrage = urllib.request.Request(basis + name, json.dumps({"schluessel": geheim, **werte}).encode(), {"apikey": offen, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(anfrage, timeout=30) as r:
            t = r.read().decode()
            return json.loads(t) if t else None
    except urllib.error.HTTPError as e:
        sys.exit(f"Datenbank antwortet mit {e.code}: {e.read().decode()[:300]}")


def plus(tag, n):
    return (datetime.date.fromisoformat(tag) + datetime.timedelta(n)).isoformat()


def lesen():
    return ruf("ea_panel_lesen", von=plus(datetime.date.today().isoformat(), -60))


def stand():
    d = lesen()
    aus = {"heute": d["heute"], "apps": {}}
    for app, rubriken in RUBRIKEN.items():
        e = d["einstellungen"].get(app, {})
        da = {(i["rubrik"], i["tag"]) for i in d["inhalte"] if i["app"] == app}
        fehlt = [{"rubrik": r, "tag": plus(d["heute"], n)} for r in rubriken if r != "gruss" and (r != "region" or e.get("ort"))
                 for n in range(VORLAUF) if (r, plus(d["heute"], n)) not in da]
        aus["apps"][app] = {
            "einstellungen": e, "fehlt": fehlt,
            "auftraege": [{k: a[k] for k in ("id", "rubrik", "tag", "text")} for a in d["auftraege"] if a["app"] == app and a["status"] == "offen"],
            "wuensche": [m["text"] for m in d["rueckmeldungen"] if m["app"] == app and m["art"] == "wunsch" and not m["erledigt"]],
            "schon_gezeigt": [{"rubrik": i["rubrik"], "tag": i["tag"], "inhalt": i["inhalt"]} for i in d["inhalte"] if i["app"] == app and i["rubrik"] != "gruss"],
        }
    return aus


def text(wert, laenge, wo):
    if not isinstance(wert, str):
        raise ValueError(f"{wo} muss Text sein")
    wert = wert.strip()
    if len(wert) > laenge:
        raise ValueError(f"{wo} ist zu lang ({len(wert)} statt höchstens {laenge} Zeichen)")
    return wert


def pruefen(rubrik, i):
    """Dieselben Regeln wie im Panel. Unbekannte Felder sind ein Fehler, keine Randnotiz."""
    erlaubt = {"tipps"} if rubrik == "region" else set(FELDER[rubrik])
    if not isinstance(i, dict) or set(i) - erlaubt:
        raise ValueError(f"unbekannte Felder: {sorted(set(i) - erlaubt) if isinstance(i, dict) else i!r}")
    if rubrik == "region":
        if not isinstance(i.get("tipps"), list) or not 1 <= len(i["tipps"]) <= 5:
            raise ValueError("ein bis fünf Tipps nötig")
        tipps = []
        for t in i["tipps"]:
            if set(t) - set(FELDER["tipp"]):
                raise ValueError(f"unbekannte Felder im Tipp: {sorted(set(t) - set(FELDER['tipp']))}")
            t = {k: text(t.get(k, ""), n, k) for k, n in FELDER["tipp"].items()}
            if not t["titel"] or not re.match(r"https://[^\s/]+\.[^\s]+$", t["link"]):
                raise ValueError("jeder Tipp braucht einen Titel und einen https-Link als Beleg")
            tipps.append(t)
        return {"tipps": tipps}
    if rubrik == "gruss":
        g = {k: text(i.get(k) or "", n, k) for k, n in FELDER["gruss"].items()}
        if not g["text"]:
            raise ValueError("der Gruß braucht einen Text")
        return {**g, "bild": None}
    r = {k: text(i.get(k, ""), n, k) for k, n in FELDER["raetsel"].items() if n}
    r["auswahl"] = [text(a, 200, "auswahl") for a in i.get("auswahl", [])]
    if not all(r[k] for k in ("frage", "loesung", "erklaerung")):
        raise ValueError("Frage, Lösung und Erklärung sind Pflicht")
    if r["auswahl"] and (r["auswahl"].count(r["loesung"]) != 1 or len(set(r["auswahl"])) != len(r["auswahl"])):
        raise ValueError("die Lösung muss genau einmal in der Auswahl stehen, ohne Dopplungen")
    return r


def eintragen(datei):
    d = lesen()
    vorhanden = {(i["app"], i["rubrik"], i["tag"]): i for i in d["inhalte"]}
    neu = json.loads(pathlib.Path(datei).read_text(encoding="utf-8"))
    for n, x in enumerate(neu):  # erst alles prüfen, dann schreiben
        try:
            if x["rubrik"] not in RUBRIKEN[x["app"]]:
                raise ValueError("Rubrik gehört nicht zu dieser App")
            datetime.date.fromisoformat(x["tag"])
            x["inhalt"] = pruefen(x["rubrik"], x["inhalt"])
        except (KeyError, ValueError, TypeError) as f:
            sys.exit(f"Eintrag {n + 1} ist nicht in Ordnung, nichts abgelegt: {f}")
    for x in neu:
        alt = vorhanden.get((x["app"], x["rubrik"], x["tag"]))
        if alt and (alt["quelle"] == "hand" or alt["status"] == "bereit" or not x.get("auftrag")):
            print(f"übersprungen, schon belegt: {x['app']} {x['rubrik']} {x['tag']}")
            if x.get("auftrag"):
                ruf("ea_panel_auftrag_stand", id=x["auftrag"], status="fehler", ergebnis="Für diesen Tag gibt es schon einen Inhalt von dir oder einen freigegebenen. Entferne ihn, dann klappt es.")
            continue
        auto = bool(d["einstellungen"].get(x["app"], {}).get("auto")) and x["rubrik"] != "gruss"
        status = "bereit" if auto else "entwurf"
        ruf("ea_panel_inhalt", app=x["app"], rubrik=x["rubrik"], tag=x["tag"], inhalt=x["inhalt"], status=status, quelle="claude")
        if x.get("auftrag"):
            ruf("ea_panel_auftrag_stand", id=x["auftrag"], status="fertig", ergebnis="Ist freigegeben." if auto else "Liegt als Entwurf bereit.")
        print(f"{status}: {x['app']} {x['rubrik']} {x['tag']}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a == ["stand"]:
        print(json.dumps(stand(), ensure_ascii=False, indent=1))
    elif len(a) == 2 and a[0] == "eintragen":
        eintragen(a[1])
    elif len(a) == 4 and a[0] == "auftrag" and a[2] in ("fertig", "fehler"):
        ruf("ea_panel_auftrag_stand", id=a[1], status=a[2], ergebnis=a[3][:2000])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
