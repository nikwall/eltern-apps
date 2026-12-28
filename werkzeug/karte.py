"""Eine Kunstpostkarte: gemeinfreies Gemälde, darunter ein Satz.

  python werkzeug/karte.py gemaelde.jpg "Erste Zeile|Zweite Zeile" karte.jpg [Mitte]

Der senkrechte Strich trennt die Zeilen. Mitte ist die Bildhöhe, die in der Mitte des Ausschnitts liegen soll,
von 0 (oben) bis 1 (unten), ohne Angabe 0.4.
"""
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

BREITE, HOCH, RAND = 1100, 860, 70
SCHRIFT = "C:/Windows/Fonts/georgia.ttf"


def karte(quelle, spruch, ziel, mitte=0.4):
    zeilen = spruch.split("|")
    with Image.open(quelle) as im:
        oben = ImageOps.fit(im.convert("RGB"), (BREITE, HOCH), centering=(0.5, 0.5))
        hoehe = round(im.height * BREITE / im.width)
        if hoehe > HOCH:
            ganz = im.convert("RGB").resize((BREITE, hoehe), Image.LANCZOS)
            y = min(max(round(hoehe * mitte - HOCH / 2), 0), hoehe - HOCH)
            oben = ganz.crop((0, y, BREITE, y + HOCH))
    groesse = 60
    while max(ImageFont.truetype(SCHRIFT, groesse).getlength(z) for z in zeilen) > BREITE - 2 * RAND:
        groesse -= 2
    if groesse < 40:
        raise SystemExit("Der Satz ist zu lang, bitte kürzen oder anders umbrechen.")
    schrift, abstand = ImageFont.truetype(SCHRIFT, groesse), round(groesse * 1.35)
    bild = Image.new("RGB", (BREITE, HOCH + 2 * RAND + abstand * len(zeilen)), "#fbf8f1")
    bild.paste(oben, (0, 0))
    stift = ImageDraw.Draw(bild)
    for n, z in enumerate(zeilen):
        stift.text((BREITE / 2, HOCH + RAND + abstand * (n + 0.5)), z, font=schrift, fill="#1d1d1b", anchor="mm")
    bild.save(ziel, quality=90)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    karte(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 0.4)
