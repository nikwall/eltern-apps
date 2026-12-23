"""Holt vom Rückkanal, welche Tipps Brigitte und Martin entfernt haben.

  python werkzeug/rueckkanal.py einrichten   legt den Leseschlüssel an und schreibt .geheim/rueckkanal.sql
  python werkzeug/rueckkanal.py holen        schreibt lokal/entfernt.json, ohne Einrichtung passiert nichts

Einrichten: diesen Befehl, dann .geheim/rueckkanal.sql im SQL-Editor von Supabase ausführen, dann in app/konfig.js
RUECKKANAL = { adresse: "https://<projekt>.supabase.co/rest/v1/rpc/", schluessel: "<öffentlicher Schlüssel>" } setzen.
"""
import hashlib
import json
import pathlib
import re
import secrets
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import inhalte as IN  # noqa: E402

GEHEIM = IN.WURZEL / ".geheim"


def einrichten():
    GEHEIM.mkdir(exist_ok=True)
    datei = GEHEIM / "rueckkanal.json"
    if not datei.exists():
        datei.write_text(json.dumps({"schluessel": secrets.token_urlsafe(24)}), encoding="utf-8")
    summe = hashlib.sha256(json.loads(datei.read_text(encoding="utf-8"))["schluessel"].encode()).hexdigest()
    sql = (IN.WURZEL / "werkzeug/rueckkanal.sql").read_text(encoding="utf-8")
    (GEHEIM / "rueckkanal.sql").write_text(f"{sql}\ninsert into public.ea_leser (pruefsumme) values ('{summe}') on conflict do nothing;\n", encoding="utf-8")
    print("Fertig. Jetzt .geheim/rueckkanal.sql im SQL-Editor von Supabase ausführen.")


def holen():
    konfig = (IN.WURZEL / "app/konfig.js").read_text(encoding="utf-8")
    adresse, offen = re.search(r'adresse: "(https://[^"]+)"', konfig), re.search(r'schluessel: "([^"]+)"', konfig)
    if not adresse or not (GEHEIM / "rueckkanal.json").exists():
        return None
    geheim = json.loads((GEHEIM / "rueckkanal.json").read_text(encoding="utf-8"))["schluessel"]
    a = urllib.request.Request(adresse.group(1) + "ea_entfernt_lesen", json.dumps({"schluessel": geheim}).encode(), {"apikey": offen.group(1), "Content-Type": "application/json"})
    with urllib.request.urlopen(a, timeout=20) as r:
        liste = json.loads(r.read())
    alle = {**IN._json(IN.LOKAL / "archiv.json", {"beitraege": {}})["beitraege"], **{g["id"]: g["beitrag"] for g in IN.lokal()["gruende"]}, **IN.lesen()["beitraege"]}
    aus = [{**x, "titel": alle[x["beitrag"]]["titel"], "rubrik": alle[x["beitrag"]]["rubrik"]} for x in liste if x["beitrag"] in alle]
    IN._ablegen(IN.LOKAL / "entfernt.json", aus)
    return aus


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["einrichten"]:
        einrichten()
    elif sys.argv[1:] == ["holen"]:
        a = holen()
        print("Der Rückkanal ist noch nicht eingerichtet." if a is None else f"{len(a)} entfernte Tipps.")
    else:
        sys.exit(__doc__)
