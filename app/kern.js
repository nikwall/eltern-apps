// Was beide Apps und der Plan teilen: Tage, Termine und die Auswahl für eine Ausgabe.
export const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

export const APPS = {
  brigitte: { name: "Brigitte", rubriken: ["boston", "musikb", "harvard", "lektion", "forschung", "postkarte", "kultur"] },
  martin: { name: "Martin", rubriken: ["boston", "musikm", "harvard", "lektion", "quiz", "witz", "konzerte"] },
};
export const TERMINE = ["kultur", "konzerte"];

// Tage sind Texte der Form 2026-12-24. Gerechnet wird mittags in UTC, so stört keine Zeitumstellung.
const TAG = 86400000;
const mittag = (t) => new Date(`${t}T12:00:00Z`);
export const plus = (t, n) => new Date(mittag(t).getTime() + n * TAG).toISOString().slice(0, 10);
export const abstand = (a, b) => Math.round((mittag(b) - mittag(a)) / TAG);
export const datum = (t, form = { weekday: "long", day: "numeric", month: "long" }) =>
  new Intl.DateTimeFormat("de-DE", { ...form, timeZone: "UTC" }).format(mittag(t));
export const istTag = (t) => /^\d{4}-\d\d-\d\d$/.test(t ?? "") && !Number.isNaN(mittag(t).getTime());

// Der neue Tag beginnt um 6 Uhr deutscher Zeit, auch wenn das Handy in einer anderen Zeitzone ist.
export function ausgabetag(jetzt = new Date()) {
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Berlin", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", hourCycle: "h23" })
    .formatToParts(jetzt).map((x) => [x.type, x.value]));
  const t = `${p.year}-${p.month}-${p.day}`;
  return Number(p.hour) < 6 ? plus(t, -1) : t;
}

// ---------- Termine ----------
// Ein Termin hat feste Tage (termine), Öffnungszeiten je Wochentag (zeiten, 1 = Montag) oder ist immer da (immer).
// Dazu ab, bis, zu (geschlossene Tage) und sonder (abweichende Zeiten an einem Tag).
export const gilt = (b, tag) => !(b.ab && tag < b.ab) && !(b.bis && tag > b.bis) && !(b.zu ?? []).includes(tag);
const offen = (e, tag) => (gilt(e, tag) ? e.sonder?.[tag] ?? e.zeiten[mittag(tag).getUTCDay() || 7] ?? null : null);
function wort(heute, tag, fest) {
  const n = fest ? null : abstand(heute, tag);
  return n === 0 ? "Heute" : n === 1 ? "Morgen" : `${datum(tag, { weekday: "long" })}, ${datum(tag, { day: "numeric", month: "numeric" })}`;
}
// Wann ist der Termin, vom Tag aus gesehen? null heißt: vorbei oder in den nächsten sieben Tagen zu.
// Mit fest steht immer das Datum da, für frühere Ausgaben.
export function wann(e, tag, fest = false) {
  if (e.termine) {
    const t = e.termine.find(([d]) => d >= tag);
    return t ? { tag: t[0], text: `${wort(tag, t[0], fest)}, ${t[1]}` } : null;
  }
  if (e.immer) return gilt(e, tag) ? { tag, text: "Immer zu sehen" } : null;
  for (let n = 0; n < 8; n++) {
    const d = plus(tag, n), z = offen(e, d);
    if (z) return { tag: d, text: `${wort(tag, d, fest)}, ${z}` };
  }
  return null;
}

// Alle Termine, die als Ersatz taugen: erst der Vorrat, dann was an anderen Tagen eingeplant ist. Frühe zuerst.
export function ersatzTermine(D, rubrik, tag, ohne) {
  const alle = [...(D.pool[rubrik] ?? []), ...Object.values(D.plan).flatMap((p) => p[rubrik] ?? [])];
  return [...new Set(alle)].filter((id) => !ohne.includes(id) && D.beitraege[id] && wann(D.beitraege[id], tag))
    .map((id, i) => ({ id, i, tag: wann(D.beitraege[id], tag).tag }))
    .sort((a, b) => a.tag.localeCompare(b.tag) || a.i - b.i).map((x) => x.id);
}
export function termineAm(D, rubrik, tag, weg = []) {
  const plan = D.plan[tag]?.[rubrik] ?? [];
  const gut = plan.filter((id) => !weg.includes(id) && D.beitraege[id] && wann(D.beitraege[id], tag));
  const rest = ersatzTermine(D, rubrik, tag, [...gut, ...weg]);
  const plaetze = plan.map((id) => (gut.includes(id) ? id : rest.shift() ?? null));
  while (plaetze.length < 3) plaetze.push(rest.shift() ?? null);
  return plaetze.filter(Boolean);
}

// ---------- Ausgabe ----------
// Der geplante Beitrag. Hat ein Tag keinen, springt der Vorrat ein, danach Älteres. So bleibt keine Ausgabe leer.
export function beitragAm(D, rubrik, tag) {
  const geplant = D.plan[tag]?.[rubrik];
  if (geplant && D.beitraege[geplant]) return geplant;
  const tage = Object.keys(D.plan).filter((t) => t < tag && D.beitraege[D.plan[t][rubrik]]).sort();
  const n = tage.length ? Math.max(0, abstand(tage.at(-1), tag) - 1) : 0;
  const frei = (D.pool[rubrik] ?? []).filter((id) => D.beitraege[id] && gilt(D.beitraege[id], tag));
  if (n < frei.length) return frei[n];
  // Harvard hängt am Datum. Ein alter Termin wäre falsch, deshalb nur Gültiges aus dem Vorrat.
  if (rubrik === "harvard") return frei.length ? frei[n % frei.length] : null;
  const alt = [...tage.map((t) => D.plan[t][rubrik]), ...frei];
  return alt.length ? alt[(n - frei.length) % alt.length] : null;
}

// Vor der ersten Ausgabe zeigen die Apps schon die erste.
export const ersteAb = (D, tag) => (tag < D.erste ? D.erste : tag);
export const nummer = (D, tag) => abstand(D.erste, tag) + 1;

export async function ladeInhalte() {
  const r = await fetch("../inhalte/inhalte.json", { cache: "no-cache" });
  if (!r.ok) throw new Error(`Inhalte: ${r.status}`);
  return r.json();
}

export const merken = {
  lesen(k, sonst = null) { try { const w = localStorage.getItem(k); return w === null ? sonst : JSON.parse(w); } catch { return sonst; } },
  schreiben(k, w) { try { localStorage.setItem(k, JSON.stringify(w)); } catch { /* Speicher gesperrt: gilt dann nur bis zum Schließen */ } },
};
