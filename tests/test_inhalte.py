"""python tests/test_inhalte.py   (arbeitet nur an Kopien im Speicher und in einem Wegwerf-Ordner)"""
import copy
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "werkzeug"))
import inhalte as IN  # noqa: E402

ECHT = IN.lesen()


class Inhalte(unittest.TestCase):
    def setUp(self):
        self.D = copy.deepcopy(ECHT)
        self.tage = sorted(self.D["plan"])
        self.ordner = tempfile.TemporaryDirectory()
        self.alt = IN.DATEI, IN.BILDER, IN.LOKAL
        o = pathlib.Path(self.ordner.name)
        IN.DATEI, IN.LOKAL = o / "inhalte/inhalte.json", o / "lokal"

    def tearDown(self):
        IN.DATEI, IN.BILDER, IN.LOKAL = self.alt
        self.ordner.cleanup()

    def test_echte_inhalte(self):
        self.assertEqual(IN.pruefen(self.D), [])

    def test_schieben(self):
        a, b = self.tage[0], self.tage[3]
        x, y = self.D["plan"][a]["quiz"], self.D["plan"][b]["quiz"]
        IN.schieben(self.D, "quiz", a, b)
        self.assertEqual((self.D["plan"][a]["quiz"], self.D["plan"][b]["quiz"]), (y, x))
        for r in ("harvard", "kultur", "konzerte"):
            with self.assertRaises(IN.Fehler):
                IN.schieben(self.D, r, a, b)

    def test_alles_ablehnen_bis_nichts_mehr_da_ist(self):
        for tag in self.tage:
            for r in IN.FELDER:
                for _ in range(20):
                    w = self.D["plan"][tag].get(r)
                    if not w:
                        break
                    i = w[0] if r in IN.TERMINE else w
                    IN.ablehnen(self.D, i, tag)
                    self.assertNotIn(i, json.dumps([self.D["plan"], self.D["pool"], list(self.D["beitraege"])]).replace('"', " ").replace(",", " ").split())
                    self.assertEqual(IN.pruefen(self.D), [])

    def test_boston_bleibt_im_viertel(self):
        i = self.D["plan"][self.tage[0]]["boston"]
        alt, neu = IN.ablehnen(self.D, i, self.tage[0])
        self.assertEqual(alt["viertel"], self.D["beitraege"][neu]["viertel"])

    def test_eintragen(self):
        neu = {"rubrik": "quiz", "tag": "2027-01-01", "inhalt": {"titel": "Test", "kurz": "Test", "jahr": "1974", "frage": "Wer?", "opts": list("abcd"), "richtig": 2,
                                                                "aufloesung": "c", "beleg": "https://example.org/x"}}
        IN.eintragen(self.D, [neu, neu], pathlib.Path("."))
        i = self.D["plan"]["2027-01-01"]["quiz"]
        self.assertEqual(self.D["beitraege"][i]["frage"], "Wer?")
        self.assertEqual(len(self.D["pool"]["quiz"]), len(ECHT["pool"]["quiz"]) + 1)  # der zweite wartet, Belegtes bleibt
        for falsch in ({"richtig": 4}, {"opts": ["a", "a", "b", "c"]}, {"beleg": ""}, {"beleg": "javascript:x"}, {"frage": "x" * 300}, {"fremd": 1}):
            with self.assertRaises(IN.Fehler, msg=str(falsch)):
                IN.eintragen(self.D, [{**neu, "inhalt": {**neu["inhalt"], **falsch}}], pathlib.Path("."))

    def test_bild_ohne_ort(self):
        from PIL import Image
        o = pathlib.Path(self.ordner.name)
        IN.BILDER = o / "bilder"
        ex = Image.Exif()
        ex[0x010F] = "Kamera"
        Image.new("RGB", (3000, 2000), "red").save(o / "x.jpg", exif=ex)
        name, masse = IN.bild_ablegen(o / "x.jpg", "boston-9")
        self.assertEqual((name, masse), ("boston-9.jpg", [1200, 800]))
        with Image.open(IN.BILDER / name) as im:
            self.assertFalse(im.getexif())

    def test_aufraeumen(self):
        o = pathlib.Path(self.ordner.name)
        IN.BILDER = o / "bilder"
        IN.BILDER.mkdir()
        for b in self.D["beitraege"].values():
            if b.get("bild"):
                (IN.BILDER / b["bild"]).write_bytes(b"x")
        self.assertEqual(IN.aufraeumen(self.D, "2027-01-05"), 0)
        n = IN.aufraeumen(self.D, "2027-02-10")
        self.assertGreater(n, 50)
        self.assertEqual(IN.pruefen(self.D), [])
        A = json.loads((IN.LOKAL / "archiv.json").read_text(encoding="utf-8"))
        self.assertEqual(set(A["beitraege"]) | set(self.D["beitraege"]), set(ECHT["beitraege"]))

    def test_auffuellen(self):
        self.D["plan"]["2027-01-01"] = {}
        IN.auffuellen(self.D, "2026-12-25")
        self.assertEqual(IN.pruefen(self.D), [])
        p = self.D["plan"]["2027-01-01"]
        self.assertTrue(all(p.get(r) for r in IN.FELDER if r != "harvard"), p)


if __name__ == "__main__":
    unittest.main()
