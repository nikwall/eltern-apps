// Zugriff auf die Inhalte. Zwei gleich gebaute Speicher: die Datenbank und, mit „?lokal“ in der
// Adresse, ein Probespeicher nur in diesem Browser.
import { DATENBANK, OEFFENTLICH } from "./konfig.js";
import { heuteBerlin, merken } from "./hilfen.js";
import { probestand } from "./probestand.js";

export class KeinZugang extends Error {}

async function ruf(name, werte) {
  const r = await fetch(DATENBANK + name, {
    method: "POST",
    headers: { apikey: OEFFENTLICH, "Content-Type": "application/json" },
    body: JSON.stringify(werte),
    signal: AbortSignal.timeout(20000),
  });
  if (r.status === 401 || r.status === 403) throw new KeinZugang("Schlüssel passt nicht");
  if (!r.ok) {
    const f = await r.json().catch(() => ({}));
    throw new Error(f.message || `Datenbank: ${r.status}`);
  }
  const t = await r.text();
  return t ? JSON.parse(t) : null;
}

export function datenbank(schluessel) {
  const f = (name, werte = {}) => ruf(name, { schluessel, ...werte });
  return {
    lesen: () => f("ea_app_lesen"),
    bild: (bild) => f("ea_bild", { bild }),
    melden: (art, inhalt, text = "") => f("ea_melden", { art, inhalt, text }),
    herzWeg: (inhalt) => f("ea_herz_weg", { inhalt }),
    panelLesen: (von) => f("ea_panel_lesen", { von }),
    inhaltSetzen: (i) => f("ea_panel_inhalt", { app: i.app, rubrik: i.rubrik, tag: i.tag, inhalt: i.inhalt, status: i.status, quelle: i.quelle }),
    inhaltWeg: (id) => f("ea_panel_inhalt_weg", { id }),
    bildNeu: (daten) => f("ea_panel_bild", { daten }),
    einstellungen: (app, daten) => f("ea_panel_einstellungen", { app, daten }),
    erledigt: (id, erledigt) => f("ea_panel_erledigt", { id, erledigt }),
    auftragNeu: (a) => f("ea_panel_auftrag", { app: a.app, rubrik: a.rubrik, tag: a.tag, text: a.text }),
    auftragWeg: (id) => f("ea_panel_auftrag_weg", { id }),
  };
}

export function probespeicher(app) {
  const K = "ea_probe";
  const neu = () => crypto.randomUUID();
  const jetzt = () => new Date().toISOString();
  const lesen = () => { let s = merken.lesen(K); if (!s) { s = probestand(); merken.schreiben(K, s); } return s; };
  const aendern = async (f) => {
    const s = lesen();
    const e = f(s);
    if (!merken.schreiben(K, s)) throw new Error("Der Probespeicher dieses Browsers ist voll");
    return e;
  };
  return {
    async lesen() {
      const s = lesen(), heute = heuteBerlin(), je = {};
      for (const i of s.inhalte.filter((x) => x.app === app && x.status === "bereit" && x.tag <= heute).sort((a, b) => a.tag.localeCompare(b.tag))) je[i.rubrik] = i;
      const { anrede, absender, ort } = s.einstellungen[app];
      return { app, heute, einstellungen: { anrede, absender, ort }, inhalte: Object.values(je), gesendet: s.rueckmeldungen.filter((m) => m.app === app && m.erstellt.slice(0, 10) === jetzt().slice(0, 10)) };
    },
    async bild(id) { return lesen().bilder[id] ?? null; },
    melden: (art, inhalt, text = "") => aendern((s) => {
      const da = art === "herz" && s.rueckmeldungen.find((m) => m.app === app && m.art === "herz" && m.inhalt === inhalt);
      if (da) return da.id;
      const id = neu();
      s.rueckmeldungen.push({ id, app, art, inhalt, text: text.trim(), erledigt: false, erstellt: jetzt() });
      return id;
    }),
    herzWeg: (inhalt) => aendern((s) => { s.rueckmeldungen = s.rueckmeldungen.filter((m) => !(m.app === app && m.art === "herz" && m.inhalt === inhalt)); }),
    async panelLesen(von) {
      const s = structuredClone(lesen());
      const juengste = (a, b) => b.erstellt.localeCompare(a.erstellt);
      return { heute: heuteBerlin(), einstellungen: s.einstellungen, inhalte: s.inhalte.filter((i) => i.tag >= von), rueckmeldungen: s.rueckmeldungen.sort(juengste), auftraege: s.auftraege.sort(juengste) };
    },
    inhaltSetzen: (i) => aendern((s) => {
      const alt = s.inhalte.find((x) => x.app === i.app && x.rubrik === i.rubrik && x.tag === i.tag);
      const satz = { id: alt?.id ?? neu(), app: i.app, rubrik: i.rubrik, tag: i.tag, inhalt: i.inhalt, status: i.status, quelle: i.quelle, geaendert: jetzt() };
      if (alt) Object.assign(alt, satz); else s.inhalte.push(satz);
      return satz.id;
    }),
    inhaltWeg: (id) => aendern((s) => { s.inhalte = s.inhalte.filter((i) => i.id !== id); }),
    bildNeu: (daten) => aendern((s) => { const id = neu(); s.bilder[id] = daten; return id; }),
    einstellungen: (a, daten) => aendern((s) => { s.einstellungen[a] = daten; }),
    erledigt: (id, erledigt) => aendern((s) => { const m = s.rueckmeldungen.find((x) => x.id === id); if (m) m.erledigt = erledigt; }),
    auftragNeu: (a) => aendern((s) => { const id = neu(); s.auftraege.push({ id, app: a.app, rubrik: a.rubrik, tag: a.tag, text: a.text.trim(), status: "offen", ergebnis: "", erstellt: jetzt() }); return id; }),
    auftragWeg: (id) => aendern((s) => { s.auftraege = s.auftraege.filter((a) => a.id !== id); }),
  };
}
