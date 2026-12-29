"""Die Inhalte beider Apps: lesen, prüfen, ergänzen, in die Apps schicken.

  python werkzeug/inhalte.py stand                was fehlt, was im Vorrat ist, Niklas' Gründe, was entfernt wurde
  python werkzeug/inhalte.py auffuellen            leere Plätze aus dem Vorrat füllen
  python werkzeug/inhalte.py lied ID [ID …]        was hinter einer Spotify-Titel-ID steckt und ob es einen Ausschnitt gibt
  python werkzeug/inhalte.py eintragen datei.json  neue Beiträge prüfen und ablegen (Form: werkzeug/aufgabe.md)
  python werkzeug/inhalte.py pruefen               alles prüfen
  python werkzeug/inhalte.py senden "Nachricht"    prüfen, aufräumen und zu GitHub schicken

Alles steht in inhalte/inhalte.json und bilder/, beides ist öffentlich. Gründe, Entferntes und das Archiv
stehen in lokal/ und verlassen den Laptop nicht.
"""
import datetime
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import urllib.request
import zoneinfo

WURZEL = pathlib.Path(__file__).resolve().parent.parent
DATEI, BILDER, LOKAL = WURZEL / "inhalte/inhalte.json", WURZEL / "bilder", WURZEL / "lokal"
VORLAUF, BEHALTEN, VORRAT = 8, 60, 3
TERMINE = ("kultur", "konzerte")
APP = {"musikb": "Brigitte", "forschung": "Brigitte", "postkarte": "Brigitte", "kultur": "Brigitte",
       "musikm": "Martin", "quiz": "Martin", "witz": "Martin", "konzerte": "Martin"}
# Pflichtfelder mit der größten Länge. „kurz“ steht im Plan, der Rest in den Apps.
MUSIK = {"titel": 60, "kurz": 60, "wer": 60, "spotify": 22, "text": 240}
TERMIN = {"titel": 90, "kurz": 40, "ort": 170}
FELDER = {
    "boston": {"titel": 60, "kurz": 40, "viertel": 30, "text": 320, "credit": 200, "alt": 300},
    "harvard": {"titel": 90, "kurz": 40, "ort": 90, "wann": 80, "text": 420, "eintritt": 60, "quelle": 60},
    "lektion": {"titel": 60, "kurz": 40, "text": 180, "art": 10, "herkunft": 130, "credit": 200, "alt": 300},
    "musikb": MUSIK, "musikm": MUSIK,
    "forschung": {"titel": 80, "kurz": 80, "wer": 20, "quelle": 60, "text": 320},
    "postkarte": {"titel": 40, "kurz": 40, "quelle": 60, "alt": 300},
    "quiz": {"titel": 40, "kurz": 40, "jahr": 4, "frage": 200, "aufloesung": 220},
    "witz": {"titel": 40, "kurz": 40, "text": 800},
    "kultur": TERMIN, "konzerte": TERMIN,
}
MIT_BILD = ("boston", "lektion", "postkarte")
FREI = {"rubrik", "beleg", "bild", "masse", "jahr", "opts", "richtig", "ab", "bis", "zu", "sonder", "termine", "zeiten", "immer"}
ISO = re.compile(r"\d{4}-\d\d-\d\d$")


class Fehler(ValueError):
    pass


def plus(tag, n):
    return (datetime.date.fromisoformat(tag) + datetime.timedelta(n)).isoformat()


def heute():
    """Der Tag, dessen Ausgabe gerade läuft: gewechselt wird um 6 Uhr deutscher Zeit."""
    j = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Berlin"))
    return (j.date() - datetime.timedelta(1 if j.hour < 6 else 0)).isoformat()


def _json(pfad, sonst):
    return json.loads(pfad.read_text(encoding="utf-8")) if pfad.exists() else sonst


def _ablegen(pfad, daten):
    """Erst daneben schreiben, dann tauschen. So gibt es nie eine halbe Datei."""
    pfad.parent.mkdir(exist_ok=True)
    neu = pfad.with_suffix(".neu")
    neu.write_text(json.dumps(daten, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(neu, pfad)


def lesen():
    return _json(DATEI, None)


def schreiben(D):
    fehler = pruefen(D)
    if fehler:
        raise Fehler("Nichts gespeichert. " + " | ".join(fehler[:5]))
    _ablegen(DATEI, D)


def lokal():
    return {"gruende": [], "offen": [], **_json(LOKAL / "rueckmeldungen.json", {})}


def lokal_schreiben(L):
    _ablegen(LOKAL / "rueckmeldungen.json", L)


# ---------- Prüfen ----------
def moeglich(e, tag):
    """Der nächste Tag, an dem ein Termin von hier aus stattfindet, sonst None. Dieselbe Regel wie wann() in app/kern.js."""
    if e.get("termine"):
        return next((t[0] for t in e["termine"] if t[0] >= tag), None)
    if e.get("immer"):
        return tag if gilt_am(e, tag) else None
    for n in range(8):
        t = plus(tag, n)
        if gilt_am(e, t) and (t in e.get("sonder", {}) or str(datetime.date.fromisoformat(t).isoweekday()) in e["zeiten"]):
            return t
    return None


def pruefe_beitrag(b, wo=""):
    r = b.get("rubrik")
    if r not in FELDER:
        raise Fehler(f"{wo}: unbekannte Rubrik {r!r}")
    fremd = set(b) - set(FELDER[r]) - FREI
    if fremd:
        raise Fehler(f"{wo}: unbekannte Felder {sorted(fremd)}")
    for k, n in FELDER[r].items():
        if not isinstance(b.get(k), str) or not b[k].strip():
            raise Fehler(f"{wo}: {k} fehlt")
        if len(b[k]) > n:
            raise Fehler(f"{wo}: {k} ist zu lang ({len(b[k])} statt höchstens {n} Zeichen)")
    if b.get("beleg") and not re.match(r"https?://[^\s/]+\.[^\s]+$", b["beleg"]):
        raise Fehler(f"{wo}: beleg muss eine Webadresse sein")
    if r in MIT_BILD:
        if not re.fullmatch(r"[a-z0-9-]+\.(jpg|png)", b.get("bild", "")) or not (BILDER / b["bild"]).exists():
            raise Fehler(f"{wo}: Bild fehlt")
        if len(b.get("masse", [])) != 2:
            raise Fehler(f"{wo}: masse fehlt")
    if r in ("musikb", "musikm") and not re.fullmatch(r"[A-Za-z0-9]{22}", b["spotify"]):
        raise Fehler(f"{wo}: spotify ist keine Titel-ID")
    if r == "lektion" and b["art"] not in ("Kurs", "Projekt"):
        raise Fehler(f"{wo}: art ist Kurs oder Projekt")
    if r == "quiz" and (len(set(b.get("opts", []))) != 4 or b.get("richtig") not in range(4)):
        raise Fehler(f"{wo}: vier verschiedene Antworten und richtig von 0 bis 3 nötig")
    tage = [b[k] for k in ("ab", "bis") if b.get(k)] + b.get("zu", []) + list(b.get("sonder", {})) + [t[0] for t in b.get("termine", [])]
    if not all(ISO.match(t) for t in tage):
        raise Fehler(f"{wo}: Tage immer als 2026-12-24")
    if r in TERMINE:
        arten = [k for k in ("termine", "zeiten", "immer") if b.get(k)]
        if len(arten) != 1:
            raise Fehler(f"{wo}: genau eines von termine, zeiten oder immer nötig")
        if arten == ["termine"] and b["termine"] != sorted(b["termine"]):
            raise Fehler(f"{wo}: termine nach Datum ordnen")
        if arten == ["zeiten"] and not set(b["zeiten"]) <= set("1234567"):
            raise Fehler(f"{wo}: zeiten nach Wochentag, 1 ist Montag")


def pruefen(D):
    f = []
    for i, b in D["beitraege"].items():
        try:
            pruefe_beitrag(b, i)
        except Fehler as x:
            f.append(str(x))
    if f:
        return f
    einmal = {}
    for tag, p in D["plan"].items():
        for r, wert in p.items():
            for i in wert if r in TERMINE else [wert]:
                b = D["beitraege"].get(i)
                if not b or b["rubrik"] != r:
                    f.append(f"{tag} {r}: {i} gibt es nicht")
                elif r in TERMINE:
                    if not moeglich(b, tag):
                        f.append(f"{tag} {r}: {i} ist an dem Tag vorbei oder zu")
                elif i in einmal:
                    f.append(f"{tag} {r}: {i} ist schon am {einmal[i]} dran")
                else:
                    einmal[i] = tag
            if r in TERMINE and len(set(wert)) != len(wert):
                f.append(f"{tag} {r}: ein Termin doppelt")
    for r, ids in D["pool"].items():
        for i in ids:
            if D["beitraege"].get(i, {}).get("rubrik") != r:
                f.append(f"Vorrat {r}: {i} gibt es nicht")
            elif i in einmal:
                f.append(f"Vorrat {r}: {i} ist schon am {einmal[i]} eingeplant")
    return f


# ---------- Ändern ----------
def gilt_am(b, tag):
    return not (b.get("ab") and tag < b["ab"]) and not (b.get("bis") and tag > b["bis"]) and tag not in b.get("zu", [])


def ersatz(D, rubrik, tag, alt=None, ohne=()):
    """Der nächste passende Beitrag aus dem Vorrat. Bei Boston möglichst aus demselben Viertel."""
    ids = [i for i in D["pool"][rubrik] if i not in ohne]
    if rubrik in TERMINE:
        ids += [i for p in D["plan"].values() for i in p.get(rubrik, []) if i not in ohne]
        ids = [i for i in ids if moeglich(D["beitraege"][i], tag)]
        return min(ids, key=lambda i: moeglich(D["beitraege"][i], tag), default=None)
    ids = [i for i in ids if gilt_am(D["beitraege"][i], tag)]
    if rubrik == "boston" and alt:
        ids.sort(key=lambda i: D["beitraege"][i]["viertel"] != alt["viertel"])
    return ids[0] if ids else None


def schieben(D, rubrik, von, nach):
    if rubrik in TERMINE or rubrik == "harvard":
        raise Fehler("Diese Rubrik hängt am Datum und lässt sich nicht verschieben")
    a, b = D["plan"].setdefault(von, {}), D["plan"].setdefault(nach, {})
    if rubrik not in a:
        raise Fehler("An dem Tag ist nichts eingeplant")
    x, y = a.pop(rubrik), b.pop(rubrik, None)
    b[rubrik] = x
    if y:
        a[rubrik] = y


def ablehnen(D, i, tag):
    """Nimmt den Beitrag ganz heraus und füllt jede Lücke aus dem Vorrat. Gibt den Ersatz am gewählten Tag zurück."""
    b = D["beitraege"].pop(i)
    r, dort = b["rubrik"], None
    D["pool"][r] = [x for x in D["pool"][r] if x != i]
    for t, p in D["plan"].items():
        if r in TERMINE and i in p.get(r, []):
            stelle = p[r].index(i)
            p[r].pop(stelle)
            neu = ersatz(D, r, t, ohne=[i, *p[r]])
            # Der Ersatz darf nicht der Abgelehnte sein, der an späteren Tagen noch steht.
            if neu:
                p[r].insert(stelle, neu)
        elif r not in TERMINE and p.get(r) == i:
            del p[r]
            neu = ersatz(D, r, t, b)
            if neu:
                p[r] = neu
                D["pool"][r].remove(neu)
        else:
            continue
        if t == tag:
            dort = neu
    return b, dort


def bild_ablegen(quelle, name):
    """Höchstens 1200 Pixel breit, ohne Aufnahmedaten wie Ort und Kamera."""
    from PIL import Image, ImageOps
    with Image.open(quelle) as im:
        im = ImageOps.exif_transpose(im)
        png = im.format == "PNG" or str(quelle).lower().endswith(".png")
        im.thumbnail((1200, 1600))
        ziel = BILDER / f"{name}.{'png' if png else 'jpg'}"
        if ziel.exists():
            raise Fehler(f"{ziel.name} gibt es schon")
        BILDER.mkdir(exist_ok=True)
        im.save(ziel, optimize=True) if png else im.convert("RGB").save(ziel, quality=86, optimize=True, progressive=True)
        return ziel.name, list(im.size)


def lied(kennung):
    """Name, Interpreten und ob der Ausschnitt ohne Konto läuft, von der Seite des Spotify-Players."""
    if not re.fullmatch(r"[A-Za-z0-9]{22}", kennung):
        raise Fehler(f"{kennung} ist keine Titel-ID")
    a = urllib.request.Request(f"https://open.spotify.com/embed/track/{kennung}", headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(a, timeout=20) as r:
            seite = r.read().decode("utf-8")
        e = json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', seite, re.S).group(1))["props"]["pageProps"]["state"]["data"]["entity"]
    except (OSError, AttributeError, KeyError, ValueError) as f:
        raise Fehler(f"Lied {kennung} nicht gefunden ({type(f).__name__})")
    return {"titel": e["name"], "wer": [k["name"] for k in e.get("artists", [])], "ausschnitt": bool((e.get("audioPreview") or {}).get("url"))}


def schluessel(b):
    return re.sub(r"\W+", "", (b.get("frage") or b["titel"]).casefold())


def alle_je(D):
    """Alles, was es je gab: laufend, abgelehnt und im Archiv."""
    return {**_json(LOKAL / "archiv.json", {"beitraege": {}})["beitraege"], **D["beitraege"], **{g["id"]: g["beitrag"] for g in lokal()["gruende"]}}


def eintragen(D, liste, ordner):
    """Neue Beiträge. Mit „tag“ nur auf einen freien Platz, sonst in den Vorrat. Belegtes bleibt immer stehen."""
    meldungen, neue_bilder = [], []
    gab_es = {(b["rubrik"], schluessel(b)) for b in alle_je(D).values()}
    try:
        for n, x in enumerate(liste, 1):
            b, tag, wo = dict(x["inhalt"]), x.get("tag"), f"Eintrag {n}"
            r = b["rubrik"] = x["rubrik"]
            if r not in FELDER:
                raise Fehler(f"{wo}: unbekannte Rubrik {r!r}")
            if not b.get("beleg") and r != "witz" and r != "lektion":
                raise Fehler(f"{wo}: beleg fehlt, die Seite, auf der die Angaben stehen")
            D["zaehler"] += 1
            i = f"{r}-{D['zaehler']}"
            if x.get("bilddatei"):
                b["bild"], b["masse"] = bild_ablegen(ordner / x["bilddatei"], i)
                neue_bilder.append(BILDER / b["bild"])
            pruefe_beitrag(b, wo)
            if (r, schluessel(b)) in gab_es:
                raise Fehler(f"{wo}: „{b['titel']}“ gab es schon")
            gab_es.add((r, schluessel(b)))
            if r in ("musikb", "musikm"):
                L = lied(b["spotify"])
                if not L["ausschnitt"]:
                    raise Fehler(f"{wo}: „{b['titel']}“ hat bei Spotify keinen Ausschnitt")
                meldungen.append(f"{i}: bei Spotify „{L['titel']}“ von {', '.join(L['wer'])}")
            D["beitraege"][i] = b
            p = D["plan"].setdefault(tag, {}) if tag else None
            if r in TERMINE:
                D["pool"][r].insert(0, i)
                meldungen.append(f"{i}: im Vorrat")
            elif tag and r not in p:
                p[r] = i
                meldungen.append(f"{i}: am {tag}")
            else:
                D["pool"][r].append(i)
                meldungen.append(f"{i}: im Vorrat" + (f", am {tag} steht schon etwas" if tag else ""))
        schreiben(D)
    except BaseException:
        for pfad in neue_bilder:
            pfad.unlink(missing_ok=True)
        raise
    return meldungen


def auffuellen(D, ab):
    """Leere Plätze der nächsten Tage aus dem Vorrat füllen."""
    voll = []
    for n in range(VORLAUF):
        tag = plus(ab, n)
        for r in FELDER:
            p = D["plan"].setdefault(tag, {})
            if r in TERMINE:
                da = [i for i in p.get(r, []) if moeglich(D["beitraege"][i], tag)]
                while len(da) < 3 and (neu := ersatz(D, r, tag, ohne=da)):
                    da.append(neu)
                    voll.append(f"{tag} {r}: {neu}")
                p[r] = da
            elif r not in p and (neu := ersatz(D, r, tag)):
                p[r] = neu
                D["pool"][r].remove(neu)
                voll.append(f"{tag} {r}: {neu}")
    D["plan"] = dict(sorted(D["plan"].items()))
    return voll


def aufraeumen(D, ab):
    """Tage, die länger als BEHALTEN her sind, ins Archiv auf dem Laptop. So weit lässt sich in den Apps zurückblättern."""
    grenze = plus(ab, -BEHALTEN)
    alt = {t: D["plan"].pop(t) for t in list(D["plan"]) if t < grenze}
    for r in TERMINE:
        D["pool"][r] = [i for i in D["pool"][r] if moeglich(D["beitraege"][i], ab)]
    dran = {i for p in D["plan"].values() for w in p.values() for i in (w if isinstance(w, list) else [w])} | {i for w in D["pool"].values() for i in w}
    weg = {i: D["beitraege"].pop(i) for i in list(D["beitraege"]) if i not in dran}
    if weg or alt:
        A = _json(LOKAL / "archiv.json", {"beitraege": {}, "plan": {}})
        A["beitraege"].update(weg)
        A["plan"].update(alt)
        _ablegen(LOKAL / "archiv.json", A)
        (LOKAL / "bilder").mkdir(parents=True, exist_ok=True)
        for b in weg.values():
            if b.get("bild") and (BILDER / b["bild"]).exists():
                shutil.move(BILDER / b["bild"], LOKAL / "bilder" / b["bild"])
    return len(weg)


# ---------- GitHub ----------
def git(*a):
    r = subprocess.run(["git", "-C", str(WURZEL), *a], capture_output=True, text=True, encoding="utf-8", timeout=90)
    if r.returncode:
        raise Fehler(f"git {a[0]}: {(r.stderr or r.stdout).strip()[-400:]}")
    return r.stdout.strip()


def ungesendet():
    """Gibt es Inhalte, die noch nicht in den Apps sind?"""
    if git("status", "--porcelain", "--", "inhalte", "bilder"):
        return True
    return bool(git("log", "--oneline", "@{upstream}..", "--", "inhalte", "bilder"))


def senden(nachricht):
    D = lesen()
    aufraeumen(D, heute())
    schreiben(D)
    git("add", "-A", "--", "inhalte", "bilder")
    if git("diff", "--cached", "--name-only", "--", "inhalte", "bilder"):
        git("commit", "-m", nachricht, "--", "inhalte", "bilder")
    if not ungesendet():
        return "Es gab nichts Neues."
    git("pull", "--rebase", "--autostash")
    git("push")
    L = lokal()
    L["offen"] = []
    lokal_schreiben(L)
    return "Unterwegs. In etwa einer Minute ist es in den Apps."


# ---------- Übersicht für die tägliche Aufgabe ----------
def stand(D):
    h, L = heute(), lokal()
    tage = [plus(h, n) for n in range(1, VORLAUF)]
    alle = alle_je(D)
    return {
        "heute": h,
        "fehlt": [{"tag": t, "rubrik": r} for t in tage for r in FELDER if (len(D["plan"].get(t, {}).get(r, [])) < 3 if r in TERMINE else r not in D["plan"].get(t, {}))],
        "vorrat_knapp": {r: n for r in FELDER if (n := sum(bool(moeglich(D["beitraege"][i], tage[-1])) if r in TERMINE else gilt_am(D["beitraege"][i], tage[-1]) for i in D["pool"][r])) < VORRAT},
        "gruende": [{k: g[k] for k in ("rubrik", "titel", "weil", "zeit")} for g in L["gruende"][-60:]],
        "entfernt": _json(LOKAL / "entfernt.json", []),
        "schon_da": {r: [b.get("frage") or b["titel"] for b in alle.values() if b["rubrik"] == r] for r in FELDER},
    }


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    try:
        D = lesen()
        if a == ["stand"]:
            print(json.dumps(stand(D), ensure_ascii=False, indent=1))
        elif a == ["pruefen"]:
            f = pruefen(D)
            print("\n".join(f) or "Alles in Ordnung.")
            sys.exit(bool(f))
        elif a == ["auffuellen"]:
            print("\n".join(auffuellen(D, heute())) or "Nichts aufzufüllen.")
            schreiben(D)
        elif len(a) > 1 and a[0] == "lied":
            for k in a[1:]:
                print(k, json.dumps(lied(k), ensure_ascii=False))
        elif len(a) == 2 and a[0] == "eintragen":
            datei = pathlib.Path(a[1]).resolve()
            print("\n".join(eintragen(D, json.loads(datei.read_text(encoding="utf-8")), datei.parent)))
            print("\n".join(auffuellen(D, heute())))
            schreiben(D)
        elif len(a) == 2 and a[0] == "senden":
            print(senden(a[1]))
        else:
            sys.exit(__doc__)
    except Fehler as f:
        sys.exit(str(f))


if __name__ == "__main__":
    main()
