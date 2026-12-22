// Beispielinhalte für den Probespeicher (?lokal). Alles hier ist erkennbar erfunden.
import { heuteBerlin, plusTage } from "./hilfen.js";

const bild = (himmel, huegel1, huegel2, licht) => "data:image/svg+xml," + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 900"><rect width="1200" height="900" fill="${himmel}"/><circle cx="880" cy="250" r="86" fill="${licht}"/><path d="M0 560Q280 400 620 530T1200 470V900H0z" fill="${huegel1}"/><path d="M0 700Q360 560 760 680T1200 640V900H0z" fill="${huegel2}"/><text x="40" y="860" font-family="Roboto,sans-serif" font-size="34" fill="#fff">Beispielbild</text></svg>`);

export function probestand() {
  const heute = heuteBerlin(), jetzt = new Date().toISOString();
  const satz = (id, app, rubrik, tag, inhalt, status = "bereit", quelle = "hand") => ({ id, app, rubrik, tag, inhalt, status, quelle, geaendert: jetzt });
  return {
    bilder: { b1: bild("#b9d3cf", "#6f9c8c", "#2f6b58", "#f7efe2"), b2: bild("#bccfe0", "#6f8fae", "#2c4d72", "#f6e7cb") },
    einstellungen: {
      mama: { anrede: "Mama", absender: "Niklas", ort: null, themen: "", auto: false },
      papa: { anrede: "Papa", absender: "Niklas", ort: null, themen: "", auto: false },
    },
    inhalte: [
      satz("i1", "mama", "gruss", heute, { bild: "b1", bildtext: "", text: "Hier steht jeden Tag ein Gruß von dir.\n\nEin, zwei Sätze reichen.", von: "Niklas" }),
      satz("i2", "mama", "region", heute, { tipps: [
        { titel: "Beispiel: Konzert in der Kirche", wann: "Samstag, 17 Uhr", ort: "Stadtkirche", text: "Hier steht in zwei Sätzen, was es gibt und warum es passt.", link: "https://example.com/" },
        { titel: "Beispiel: Ausstellung", wann: "bis 10. Januar", ort: "Museum", text: "Öffnungszeiten und Eintritt stehen kurz dabei.", link: "" },
      ] }),
      satz("i3", "papa", "raetsel", heute, { frage: "Um sechs Uhr schlägt die Kirchturmuhr sechsmal. Vom ersten bis zum letzten Schlag vergehen 5 Sekunden. Wie lange dauert es um zwölf Uhr?", auswahl: ["10 Sekunden", "11 Sekunden", "12 Sekunden"], loesung: "11 Sekunden", tipp: "Zähl nicht die Schläge, sondern die Pausen dazwischen.", erklaerung: "Sechs Schläge haben fünf Pausen, jede dauert also eine Sekunde. Zwölf Schläge haben elf Pausen." }),
      satz("i4", "papa", "gruss", heute, { bild: "b2", bildtext: "", text: "Hier steht jeden Tag ein Gruß von dir.", von: "Niklas" }),
      satz("i5", "papa", "raetsel", plusTage(heute, 1), { frage: "Wie geht es weiter?\n1\n11\n21\n1211\n111221", auswahl: [], loesung: "312211", tipp: "Lies jede Zeile laut vor.", erklaerung: "Jede Zeile beschreibt die vorige. 111221 sind drei Einsen, zwei Zweien, eine Eins: 31 22 11." }, "entwurf", "claude"),
    ],
    rueckmeldungen: [],
    auftraege: [],
  };
}
