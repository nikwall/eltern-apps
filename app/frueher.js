// Zurückblättern: welche früheren Ausgaben es gibt und was darin steht.
// Eigene Datei, damit ein Handy mit langsamem Netz nie eine neue app.js mit einer alten kern.js mischt.
import { APPS, TERMINE, wann } from "./kern.js";

// Eine frühere Ausgabe zeigt nur, was für ihren Tag eingeplant war. Ein Griff in den Vorrat würde Kommendes verraten.
export function geplantAm(D, rubrik, tag) {
  const id = D.plan[tag]?.[rubrik];
  return id && D.beitraege[id] ? id : null;
}
export const termineDamals = (D, rubrik, tag, weg = []) =>
  (D.plan[tag]?.[rubrik] ?? []).filter((id) => !weg.includes(id) && D.beitraege[id] && wann(D.beitraege[id], tag));

// Alle Tage vor heute, für die noch Beiträge da sind, der älteste zuerst.
export const fruehereTage = (D, app, heute) => Object.keys(D.plan)
  .filter((t) => t >= D.erste && t < heute && APPS[app].rubriken.some((r) => !TERMINE.includes(r) && geplantAm(D, r, t))).sort();

// „Heute 10 bis 17 Uhr“ stimmt nur am Tag selbst.
export const ohneHeute = (text) => String(text ?? "").replace(/^Heute,? /, "").replace(/^./, (c) => c.toUpperCase());
