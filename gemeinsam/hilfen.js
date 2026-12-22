// Kleine Helfer für die Apps und das Panel.
export const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
export const absaetze = (s) => esc(s).split(/\n{2,}/).map((a) => `<p>${a.replace(/\n/g, "<br>")}</p>`).join("");

// Nur echte https-Adressen werden zu Links.
export function sichererLink(s) {
  try { const u = new URL(String(s)); return u.protocol === "https:" ? u.href : null; } catch { return null; }
}

// Tage sind Texte der Form 2026-12-24. Gerechnet wird mittags in UTC, so stört keine Zeitumstellung.
const mittag = (tag) => new Date(`${tag}T12:00:00Z`);
export const plusTage = (tag, n) => { const d = mittag(tag); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
export const heuteBerlin = () => new Intl.DateTimeFormat("sv-SE", { timeZone: "Europe/Berlin" }).format(new Date());
export const tagText = (tag, form = { weekday: "long", day: "numeric", month: "long" }) =>
  new Intl.DateTimeFormat("de-DE", { ...form, timeZone: "UTC" }).format(mittag(tag));
export const uhrText = (iso) => new Intl.DateTimeFormat("de-DE", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Berlin" }).format(new Date(iso));

export const merken = {
  lesen(k, sonst = null) { try { const w = localStorage.getItem(k); return w === null ? sonst : JSON.parse(w); } catch { return sonst; } },
  schreiben(k, w) { try { localStorage.setItem(k, JSON.stringify(w)); return true; } catch { return false; } },
  weg(k) { try { localStorage.removeItem(k); } catch { /* Speicher gesperrt */ } },
};

// Zugangsschlüssel: vier Gruppen zu fünf Zeichen, ohne verwechselbare wie 0/O und 1/I.
export function schluesselPutzen(s) {
  const roh = String(s ?? "").toUpperCase().replace(/[^A-Z0-9]/g, "");
  return /^[A-HJ-NP-Z2-9]{20}$/.test(roh) ? roh.match(/.{5}/g).join("-") : null;
}

export const LOKAL = new URLSearchParams(location.search).has("lokal");
