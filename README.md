# Brigittes Crimson und Martins Postille

Zwei kleine Apps mit je einer Ausgabe am Tag und ein Plan, um sie zu füllen. Der neue Tag beginnt um 6 Uhr deutscher Zeit.

- Brigittes Crimson: https://nikwall.github.io/eltern-apps/brigitte/
- Martins Postille: https://nikwall.github.io/eltern-apps/martin/
- Plan für sieben Tage: https://nikwall.github.io/eltern-apps/plan/ (nur ansehen, ändern am Laptop)

## Aufs Handy

- Android: Link in Chrome öffnen, Menü mit den drei Punkten, „Zum Startbildschirm hinzufügen“, „Installieren“.
- iPhone: Link in Safari öffnen, Teilen, „Zum Home-Bildschirm“, „Hinzufügen“.

Ein Code ist nicht nötig. Was die beiden entfernen oder im Quiz tippen, merkt sich das Handy. Ohne Netz erscheint die letzte Fassung.

## Plan am Laptop

`Plan.cmd` doppelt anklicken. Beiträge antippen, verschieben oder mit Grund ablehnen, dann „In die Apps schicken“. Nach etwa einer Minute ist es online.
Harvard, Kultur und Konzerte hängen am Datum und lassen sich nur ablehnen.

## Aufbau

| Ordner | Zweck |
|---|---|
| `inhalte/inhalte.json`, `bilder/` | alle Beiträge, der Plan je Tag und der Vorrat |
| `app/` | was beide Apps teilen: Tageswechsel, Termine, Darstellung, Betrieb ohne Netz |
| `brigitte/`, `martin/` | Aussehen, Symbol und Startseite je App |
| `plan/` | der Plan, dazu `werkzeug/plan.py`, das am Laptop speichert und schickt |
| `werkzeug/inhalte.py` | Inhalte prüfen, ergänzen, schicken |
| `werkzeug/aufgabe.md` | Auftrag für den täglichen Nachschub durch Claude |
| `werkzeug/rueckkanal.*` | meldet zurück, was die beiden entfernen. Noch nicht eingerichtet |
| `lokal/`, `.geheim/` | Gründe, Archiv und Schlüssel, nur auf dem Laptop |
| `entwurf/` | die Vorlage |

Fehlt für einen Tag etwas, springt der Vorrat ein, danach wiederholt sich Älteres. Eine Ausgabe bleibt also nie leer.
In beiden Apps lässt sich zu früheren Ausgaben zurückblättern, bis zu 60 Tage. Sie zeigen nur, was für den Tag geplant war, Termine mit festem Datum.
Die Regeln dazu stehen in `app/frueher.js`.

Mit `?tag=2026-12-31` zeigt eine App die Ausgabe eines bestimmten Tages, ohne etwas zu merken.

Das Repository ist öffentlich. Familienfotos, Grüße, Schlüssel und Adressen gehören nicht hinein. Lektionen kommen nur aus veröffentlichten
Projekten und aus Kurswissen in eigenen Worten, ohne Folien oder Kursunterlagen.

## Prüfen

    node --test tests/
    python tests/test_inhalte.py

## Entwurf

Die Vorlage, nach der die Apps gebaut sind. Ihre Inhalte sind vom 22.12.2026 und ändern in den Apps nichts mehr.

Ansehen, aus diesem Ordner:

    python -m http.server 8823 --bind 127.0.0.1 --directory entwurf

Dann `http://localhost:8823/ansicht.html`. Oben stehen die beiden Apps mit je zwei Zuständen, darunter dein Plan.
Knöpfe und Antworten lassen sich anklicken. Der Spotify-Player ist im Entwurf nur gezeichnet.

| Datei | Inhalt |
|---|---|
| `entwurf/werk/inhalt.py` | alle Inhalte: Postkarten, Forschung, Lieder, Witze, Quiz, Harvard, Termine, dazu Plan und Ersatz |
| `entwurf/werk/boston.json` | Texte und Bildnachweise der Stadtführung |
| `entwurf/werk/bilder.json` | welches Bild zu welchem Beitrag gehört, die Dateien liegen in `entwurf/_blob/` |
| `entwurf/werk/apps.py` | baut die beiden Apps |
| `entwurf/werk/niklas.py`, `niklas_logik.js` | bauen deinen Plan |
| `entwurf/laufzeit.js` | zeichnet die Seiten aus `project/` im Browser |
| `entwurf/project/` | die gebauten Seiten und `canvas.json`, so wie im Entwurf bei Claude |

Nach einer Änderung an den Inhalten neu bauen, aus `entwurf/`:

    python -I werk/apps.py 3320 3260
    python -I werk/niklas.py 1600

Die Zahlen sind die Höhen in Pixeln: Brigitte, Martin, Plan. Wird eine Seite länger, die Zahl erhöhen und in
`project/canvas.json` bei den Brettern nachziehen.

Ein neues Bild als Datei in `entwurf/_blob/` legen und in `werk/bilder.json` eintragen. Bilder von Wikimedia Commons holt
`python -I werk/hol_commons.py <ordner> <name>=<Dateiname auf Commons>`, mit Lizenz und Urheber. Für den Entwurf bei Claude
muss ein neues Bild dort hochgeladen werden.

