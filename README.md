# Eltern-Apps

Zwei private Apps mit je einem Startbildschirm und ein Panel, um sie zu füllen.

Zum Ansehen, Stand 23.12.2026:

- Brigittes Crimson: https://nikwall.github.io/eltern-apps/brigitte/
- Martins Postille: https://nikwall.github.io/eltern-apps/martin/
- Plan für sieben Tage: https://nikwall.github.io/eltern-apps/plan/

Diese drei Seiten zeigen den Entwurf aus `entwurf/` (siehe unten): Sie speichern nichts, und die Ausgabe ist fest auf
Dienstag, 22. Dezember gestellt. Die Apps in `mama/`, `papa/` und `panel/` sind noch die erste Fassung mit Foto und Gruß.

| Ordner | Zweck |
|---|---|
| `mama/` | Foto und Gruß, Tipps für die Region mit Wetter |
| `papa/` | Rätsel, Foto und Gruß |
| `panel/` | Inhalte je Tag schreiben, freigeben, bei Claude bestellen; Nachrichten lesen; Einstellungen |
| `gemeinsam/` | was beide Apps teilen; Rubriken je App stehen in `konfig.js` |
| `werkzeug/` | Datenbank, Schlüssel, Laptop-Aufgabe |
| `entwurf/` | Entwurf: Brigittes Crimson, Martins Postille, dein Plan für sieben Tage |
| `brigitte/`, `martin/`, `plan/` | je eine Seite, die den Entwurf auf Handy und Laptop zeigt |
| `.geheim/` | Schlüssel und Links, nicht im Repository |

Gedacht ist: Die Seiten sind öffentlich erreichbar, die Inhalte nicht. Sie liegen in Supabase und kommen nur mit dem passenden Schlüssel heraus.
Jede App sieht nur ihre eigenen, freigegebenen Inhalte bis heute. Ein Tag ohne neuen Inhalt zeigt den letzten.

## Ausprobieren ohne Datenbank

    python -m http.server 8821 --bind 127.0.0.1

Dann `http://localhost:8821/panel/?lokal`, `/mama/?lokal` und `/papa/?lokal`. Alles bleibt in diesem Browser.

## Einrichten

1. `werkzeug/datenbank.sql` im SQL-Editor von Supabase ausführen.
2. `python werkzeug/schluessel.py <Adresse der Apps>` ausführen, danach `.geheim/zugang.sql` im SQL-Editor.
3. `python werkzeug/ea.py eintragen startinhalte/papa_raetsel.json` legt 14 Rätsel als Entwürfe an.
4. Links aus `.geheim/zugang.txt` auf den Handys öffnen.
   - Android (Chrome): Menü, „App installieren“ oder „Zum Startbildschirm hinzufügen“.
   - iPhone (Safari): Teilen, „Zum Home-Bildschirm“. Fragt die App beim ersten Öffnen nach dem Code, einmal eingeben.

## Prüfen

`werkzeug/datenbank_test.mjs` testet die Zugriffsregeln, `werkzeug/probeserver.mjs` zeigt alles mit einer Datenbank im Arbeitsspeicher.
Beide brauchen das Paket `@electric-sql/pglite` in einem Ordner außerhalb des Projekts.

Wetter und Ortssuche: Open-Meteo (CC BY 4.0). Schrift: Roboto.

## Entwurf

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

Die Lektion des Tages (`le(...)` in `inhalt.py`) hat ein Bild, einen Satz und die Herkunft, Kurs oder Projekt. Weil das Repository
öffentlich ist, kommen nur veröffentlichte Projekte hinein und Kurswissen in eigenen Worten, keine Folien oder Kursunterlagen.

Ein neues Bild als Datei in `entwurf/_blob/` legen und in `werk/bilder.json` eintragen. Bilder von Wikimedia Commons holt
`python -I werk/hol_commons.py <ordner> <name>=<Dateiname auf Commons>`, mit Lizenz und Urheber. Für den Entwurf bei Claude
muss ein neues Bild dort hochgeladen werden.

Das Repository ist öffentlich. Familienfotos, Grüße, Schlüssel und Adressen gehören nicht hinein.
