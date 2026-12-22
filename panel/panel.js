// Das Eingabe-Panel: Inhalte je Tag schreiben, freigeben oder bei Claude bestellen, Nachrichten lesen, Einstellungen.
import { APPS, RUBRIKEN } from "../gemeinsam/konfig.js";
import { datenbank, probespeicher, KeinZugang } from "../gemeinsam/speicher.js";
import { esc, plusTage, tagText, uhrText, heuteBerlin, merken, schluesselPutzen, sichererLink, LOKAL } from "../gemeinsam/hilfen.js";
import { orteSuchen } from "../gemeinsam/wetter.js";

const wurzel = document.getElementById("panel");
const K = "ea_schluessel_panel";
const TAGE = 21;
const ANSICHTEN = { inhalte: "Inhalte", nachrichten: "Nachrichten", auftraege: "Aufträge", einstellungen: "Einstellungen" };
const BESTELLEN = {
  gruss: ["Vorschlag schreiben lassen", "Worum soll es gehen? Zum Beispiel: Danke für das Wochenende"],
  region: ["Suchen lassen", "Was soll Claude suchen? Leer lassen für passende Tipps rund um den Ort"],
  raetsel: ["Erzeugen lassen", "Wünsche an das Rätsel? Zum Beispiel: Logik, mittelschwer"],
};
const z = { speicher: null, d: null, app: "mama", ansicht: "inhalte", tag: heuteBerlin(), formulare: new Map(), bilder: new Map(), meldung: "", orte: null };

// ---------- Formularstand ----------
const schl = (rubrik, app = z.app, tag = z.tag) => `${app}|${rubrik}|${tag}`;
const satz = (rubrik, app = z.app, tag = z.tag) => z.d.inhalte.find((i) => i.app === app && i.rubrik === rubrik && i.tag === tag);
const leer = (rubrik) => ({
  gruss: { bild: null, bildtext: "", text: "", von: z.d.einstellungen[z.app].absender || "Niklas" },
  region: { tipps: [{ titel: "", wann: "", ort: "", text: "", link: "" }] },
  raetsel: { frage: "", auswahl: [], loesung: "", tipp: "", erklaerung: "" },
})[rubrik];

function formular(rubrik) {
  const s = schl(rubrik);
  if (!z.formulare.has(s)) z.formulare.set(s, { inhalt: structuredClone(satz(rubrik)?.inhalt ?? leer(rubrik)), geaendert: false });
  return z.formulare.get(s);
}

// Gibt den gespeicherten Inhalt zurück oder sagt, was noch fehlt.
function pruefen(rubrik, i) {
  const t = (s) => String(s ?? "").trim();
  if (rubrik === "gruss") {
    if (!i.bild && !t(i.text)) return { fehler: "Es fehlt ein Foto oder ein Text." };
    return { inhalt: { bild: i.bild || null, bildtext: t(i.bildtext), text: t(i.text), von: t(i.von) } };
  }
  if (rubrik === "region") {
    const tipps = i.tipps.map((x) => Object.fromEntries(["titel", "wann", "ort", "text", "link"].map((k) => [k, t(x[k])]))).filter((x) => Object.values(x).some(Boolean));
    if (!tipps.length) return { fehler: "Es fehlt ein Tipp." };
    if (tipps.some((x) => !x.titel)) return { fehler: "Jeder Tipp braucht einen Titel." };
    if (tipps.some((x) => x.link && !sichererLink(x.link))) return { fehler: "Links müssen mit https:// beginnen." };
    return { inhalt: { tipps } };
  }
  const auswahl = i.auswahl.map(t).filter(Boolean);
  if (!t(i.frage)) return { fehler: "Es fehlt die Frage." };
  if (!t(i.loesung)) return { fehler: "Es fehlt die Lösung." };
  if (auswahl.length && !auswahl.includes(t(i.loesung))) return { fehler: "Die Lösung muss genauso in der Auswahl stehen." };
  return { inhalt: { frage: t(i.frage), auswahl, loesung: t(i.loesung), tipp: t(i.tipp), erklaerung: t(i.erklaerung) } };
}

// ---------- Laden ----------
async function laden() {
  try {
    z.d = await z.speicher.panelLesen(plusTage(heuteBerlin(), -14));
  } catch (e) {
    if (e instanceof KeinZugang) { merken.weg(K); frageCode("Dieser Code passt nicht."); return; }
    wurzel.innerHTML = `<div class="zugang"><h1>Keine Verbindung</h1><p>${esc(e.message)}</p><button class="knopf" id="neu">Noch einmal versuchen</button></div>`;
    wurzel.querySelector("#neu").addEventListener("click", laden);
    return;
  }
  // Nur angefangene Texte bleiben stehen, alles andere kommt frisch aus der Datenbank.
  for (const [k, f] of z.formulare) if (!f.geaendert) z.formulare.delete(k);
  zeichnen();
}

async function bildHolen(id) {
  if (!id || z.bilder.has(id)) return;
  z.bilder.set(id, null);
  const d = await z.speicher.bild(id).catch(() => null);
  if (!d) { z.bilder.delete(id); return; }
  z.bilder.set(id, d);
  wurzel.querySelectorAll(`[data-bild="${id}"]`).forEach((b) => { b.src = d; b.hidden = false; });
  vorschau();
}

// Verkleinern und neu kodieren. Dabei fallen auch Ort und Zeit aus den Fotodaten weg.
async function fotoLesen(datei) {
  const b = await createImageBitmap(datei, { imageOrientation: "from-image" });
  for (const [kante, guete] of [[1400, 0.82], [1200, 0.76], [1000, 0.7]]) {
    const f = Math.min(1, kante / Math.max(b.width, b.height));
    const c = Object.assign(document.createElement("canvas"), { width: Math.round(b.width * f), height: Math.round(b.height * f) });
    c.getContext("2d").drawImage(b, 0, 0, c.width, c.height);
    const d = c.toDataURL("image/jpeg", guete);
    if (d.length < 900000) return d;
  }
  throw new Error("Das Foto ist zu groß.");
}

// ---------- Darstellung ----------
const feld = (rubrik, name, titel, wert, { zeilen = 0, hinweis = "", n = null } = {}) => {
  const id = `f-${rubrik}-${name}${n === null ? "" : `-${n}`}`, attr = `id="${id}" data-rubrik="${rubrik}" data-feld="${name}"${n === null ? "" : ` data-n="${n}"`}`;
  return `<div class="feld"><label for="${id}">${titel}</label>${zeilen ? `<textarea ${attr} rows="${zeilen}" placeholder="${esc(hinweis)}">${esc(wert)}</textarea>` : `<input ${attr} value="${esc(wert)}" placeholder="${esc(hinweis)}">`}</div>`;
};

const FORMULAR = {
  gruss(i) {
    const d = i.bild && z.bilder.get(i.bild);
    return `<div class="foto">${i.bild ? `<img data-bild="${esc(i.bild)}" alt="Ausgewähltes Foto" ${d ? `src="${esc(d)}"` : "hidden"}>` : ""}
        <div><label class="knopf leicht" for="foto">${i.bild ? "Anderes Foto" : "Foto wählen"}</label><input type="file" id="foto" accept="image/*" class="versteckt">${i.bild ? '<button class="text" data-tun="fotoWeg">Foto entfernen</button>' : ""}</div></div>
      ${feld("gruss", "text", "Gruß", i.text, { zeilen: 4 })}
      <div class="paar">${feld("gruss", "von", "Unterschrift", i.von)}${feld("gruss", "bildtext", "Bildunterschrift", i.bildtext)}</div>`;
  },
  region: (i) => i.tipps.map((t, n) => `<fieldset><legend>Tipp ${n + 1}</legend>
      ${feld("region", "titel", "Titel", t.titel, { n })}
      <div class="paar">${feld("region", "wann", "Wann", t.wann, { n, hinweis: "Samstag, 17 Uhr" })}${feld("region", "ort", "Wo", t.ort, { n })}</div>
      ${feld("region", "text", "Beschreibung", t.text, { n, zeilen: 2 })}
      ${feld("region", "link", "Link", t.link, { n, hinweis: "https://" })}
      ${i.tipps.length > 1 ? `<button class="text" data-tun="tippWeg" data-n="${n}">Tipp entfernen</button>` : ""}</fieldset>`).join("")
    + (i.tipps.length < 5 ? '<button class="text" data-tun="tippNeu">Weiterer Tipp</button>' : ""),
  raetsel: (i) => `${feld("raetsel", "frage", "Frage", i.frage, { zeilen: 4 })}
      ${feld("raetsel", "auswahl", "Auswahl, eine Antwort je Zeile (darf leer bleiben)", i.auswahl.join("\n"), { zeilen: 3 })}
      ${feld("raetsel", "loesung", "Lösung", i.loesung)}
      ${feld("raetsel", "tipp", "Tipp", i.tipp)}
      ${feld("raetsel", "erklaerung", "Erklärung", i.erklaerung, { zeilen: 3 })}`,
};

const standWort = (s) => (!s ? "fehlt" : s.status === "bereit" ? "bereit" : "Entwurf");
const standTag = (s) => `<span class="stand ${!s ? "fehlt" : s.status}">${standWort(s)}</span>`;

function inhalte() {
  const tage = Array.from({ length: TAGE }, (_, n) => plusTage(z.d.heute, n));
  if (!tage.includes(z.tag)) z.tag = z.d.heute;
  const liste = tage.map((t) => `<button class="tag" data-tun="tag" data-tag="${t}" aria-current="${t === z.tag}">
      <b>${t === z.d.heute ? "Heute" : tagText(t, { weekday: "short", day: "numeric", month: "short" })}</b>
      ${APPS[z.app].rubriken.map((r) => `<span class="zeile"><span>${RUBRIKEN[r]}</span>${standTag(satz(r, z.app, t))}</span>`).join("")}</button>`).join("");
  const andere = z.app === "mama" ? "papa" : "mama";
  const editoren = APPS[z.app].rubriken.map((r) => {
    const f = formular(r), s = satz(r), offen = z.d.auftraege.filter((a) => a.app === z.app && a.rubrik === r && a.tag === z.tag && a.status === "offen");
    if (r === "gruss") bildHolen(f.inhalt.bild);
    return `<section class="editor" data-editor="${r}"><div class="titelzeile"><h2>${RUBRIKEN[r]}</h2>${standTag(s)}${s?.quelle === "claude" ? '<span class="leise">von Claude</span>' : ""}<span class="leise ungesichert" ${f.geaendert ? "" : "hidden"}>nicht gespeichert</span></div>
      ${FORMULAR[r](f.inhalt)}
      ${r === "gruss" && APPS[andere].rubriken.includes(r) ? `<label class="haken"><input type="checkbox" id="auch"> Auch für ${APPS[andere].name} übernehmen</label>` : ""}
      <p class="fehler" role="alert"></p>
      <div class="reihe"><button class="knopf" data-tun="speichern" data-rubrik="${r}" data-status="bereit">Freigeben</button>
        <button class="knopf leicht" data-tun="speichern" data-rubrik="${r}" data-status="entwurf">Als Entwurf speichern</button>
        ${s ? `<button class="text" data-tun="inhaltWeg" data-id="${esc(s.id)}" data-rubrik="${r}">Entfernen</button>` : ""}</div>
      <div class="bestellen"><label for="b-${r}">Claude beauftragen</label><div class="paar eng"><input id="b-${r}" maxlength="2000" placeholder="${esc(BESTELLEN[r][1])}"><button class="knopf leicht" data-tun="bestellen" data-rubrik="${r}">${BESTELLEN[r][0]}</button></div>
        ${offen.map((a) => `<p class="leise">Wartet auf den nächsten Lauf am Laptop${a.text ? `: ${esc(a.text)}` : ""}. <button class="text" data-tun="auftragWeg" data-id="${esc(a.id)}">Zurückziehen</button></p>`).join("")}</div>
    </section>`;
  }).join("");
  return `<div class="inhalte"><nav class="tage" aria-label="Tage">${liste}</nav>
    <div class="mitte"><h1>${tagText(z.tag)}</h1>${editoren}</div>
    <aside class="vorschau"><h2>So sieht ${APPS[z.app].name} den Tag</h2><iframe title="Vorschau" src="../${z.app}/?vorschau"></iframe></aside></div>`;
}

function nachrichten() {
  const art = { herz: "Herz", antwort: "Antwort", wunsch: "Wunsch an die App" };
  const alle = z.d.rueckmeldungen.filter((m) => m.app === z.app);
  return `<div class="schmal"><h1>Nachrichten von ${APPS[z.app].name}</h1>${alle.length ? `<ul class="karten">${alle.map((m) => {
    const i = z.d.inhalte.find((x) => x.id === m.inhalt);
    return `<li class="${m.erledigt ? "erledigt" : ""}"><p class="leise">${art[m.art]}${i ? ` zu ${RUBRIKEN[i.rubrik]}, ${tagText(i.tag, { day: "numeric", month: "long" })}` : ""} · ${tagText(m.erstellt.slice(0, 10), { day: "numeric", month: "short" })}, ${uhrText(m.erstellt)}</p>
      ${m.text ? `<p class="nachricht">${esc(m.text)}</p>` : ""}<button class="text" data-tun="erledigt" data-id="${esc(m.id)}" data-wert="${!m.erledigt}">${m.erledigt ? "Wieder öffnen" : "Erledigt"}</button></li>`;
  }).join("")}</ul>` : `<p class="leise">Noch keine Nachrichten. Offene Wünsche liest auch Claude beim nächsten Lauf.</p>`}</div>`;
}

function auftraege() {
  const wort = { offen: "wartet", fertig: "fertig", fehler: "nicht geklappt" };
  const alle = z.d.auftraege.filter((a) => a.app === z.app);
  return `<div class="schmal"><h1>Aufträge für ${APPS[z.app].name}</h1>${alle.length ? `<ul class="karten">${alle.map((a) => `<li><p class="leise">${RUBRIKEN[a.rubrik]} für ${tagText(a.tag, { day: "numeric", month: "long" })} · ${wort[a.status]}</p>
      <p class="nachricht">${esc(a.text || BESTELLEN[a.rubrik][0])}</p>${a.ergebnis ? `<p>${esc(a.ergebnis)}</p>` : ""}
      <div class="reihe"><button class="text" data-tun="oeffnen" data-tag="${a.tag}">Tag öffnen</button><button class="text" data-tun="auftragWeg" data-id="${esc(a.id)}">Entfernen</button></div></li>`).join("")}</ul>`
    : '<p class="leise">Keine Aufträge. Du gibst sie im jeweiligen Tag unter „Claude beauftragen“ auf.</p>'}</div>`;
}

function einstellungen() {
  const e = z.d.einstellungen[z.app] ?? {};
  return `<div class="schmal"><h1>Einstellungen für ${APPS[z.app].name}</h1><form id="einst">
      <div class="paar"><div class="feld"><label for="e-anrede">Anrede</label><input id="e-anrede" value="${esc(e.anrede ?? APPS[z.app].name)}"></div>
      <div class="feld"><label for="e-absender">Antworten gehen an</label><input id="e-absender" value="${esc(e.absender ?? "Niklas")}"></div></div>
      ${APPS[z.app].rubriken.includes("region") ? `<div class="feld"><label for="e-ort">Ort für Wetter und Tipps</label><div class="paar eng"><input id="e-ort" placeholder="${e.ort ? "Anderen Ort suchen" : "Ort eingeben"}"><button type="button" class="knopf leicht" data-tun="ortSuchen">Suchen</button></div>
        <p>${e.ort ? `Eingestellt: <b>${esc(e.ort.name)}</b>, ${esc(e.ort.zusatz ?? "")}` : "Noch kein Ort eingestellt. Ohne Ort gibt es kein Wetter und keine Suche."}</p>
        ${z.orte ? (z.orte.length ? `<div class="orte">${z.orte.map((o, n) => `<button type="button" class="text" data-tun="ortWahl" data-n="${n}">${esc(o.name)}, ${esc(o.zusatz)}</button>`).join("")}</div>` : "<p>Kein Ort mit diesem Namen gefunden.</p>") : ""}</div>` : ""}
      <div class="feld"><label for="e-themen">Hinweise für Claude</label><textarea id="e-themen" rows="5" placeholder="Was passt, was nicht? Zum Beispiel: gern klassische Musik, kein Jazz, höchstens 30 Minuten Fahrt">${esc(e.themen ?? "")}</textarea></div>
      <label class="haken"><input type="checkbox" id="e-auto" ${e.auto ? "checked" : ""}> Inhalte von Claude ohne meine Freigabe zeigen</label>
      <p class="fehler" role="alert"></p><div class="reihe"><button class="knopf">Speichern</button></div></form></div>`;
}

function zeichnen() {
  const neu = z.d.rueckmeldungen.filter((m) => !m.erledigt).reduce((s, m) => ({ ...s, [m.app]: (s[m.app] ?? 0) + 1 }), {});
  const oben = window.scrollY, tageOben = wurzel.querySelector(".tage")?.scrollTop, tageLinks = wurzel.querySelector(".tage")?.scrollLeft;
  wurzel.innerHTML = `<header><div class="apps" role="group" aria-label="App">${Object.entries(APPS).map(([a, x]) => `<button data-tun="app" data-app="${a}" aria-pressed="${a === z.app}">${x.name}</button>`).join("")}</div>
      <nav aria-label="Bereiche">${Object.entries(ANSICHTEN).map(([a, t]) => `<button data-tun="ansicht" data-ansicht="${a}" aria-current="${a === z.ansicht}">${t}${a === "nachrichten" && neu[z.app] ? ` <b>${neu[z.app]}</b>` : ""}</button>`).join("")}</nav>
      ${LOKAL ? '<p class="probe">Probe, nur in diesem Browser</p>' : ""}</header>
    <main>${{ inhalte, nachrichten, auftraege, einstellungen }[z.ansicht]()}</main><p class="meldung" role="status">${esc(z.meldung)}</p>`;
  const tage = wurzel.querySelector(".tage");
  if (tage && tageOben !== undefined) { tage.scrollTop = tageOben; tage.scrollLeft = tageLinks; }
  window.scrollTo(0, oben);
  if (z.meldung) { clearTimeout(zeichnen.uhr); zeichnen.uhr = setTimeout(() => { z.meldung = ""; const m = wurzel.querySelector(".meldung"); if (m) m.textContent = ""; }, 4000); }
}

// Der Tag, wie ihn die App zeigen würde: das Formular, sonst der jüngste freigegebene Inhalt davor.
function vorschau() {
  const rahmen = wurzel.querySelector(".vorschau iframe");
  if (!rahmen) return;
  const inh = APPS[z.app].rubriken.map((r) => {
    const ok = pruefen(r, formular(r).inhalt);
    if (ok.inhalt) return { id: `vorschau-${r}-${z.tag}`, rubrik: r, tag: z.tag, inhalt: ok.inhalt };
    return z.d.inhalte.filter((i) => i.app === z.app && i.rubrik === r && i.status === "bereit" && i.tag <= z.tag).at(-1);
  }).filter(Boolean);
  const bild = inh.find((i) => i.rubrik === "gruss")?.inhalt.bild;
  if (bild && !z.bilder.has(bild)) bildHolen(bild);
  rahmen.contentWindow.postMessage({ art: "stand", stand: { app: z.app, heute: z.tag, einstellungen: { ...z.d.einstellungen[z.app] }, inhalte: inh, gesendet: [] }, bild: bild && z.bilder.get(bild) ? { id: bild, daten: z.bilder.get(bild) } : null }, location.origin);
}
window.addEventListener("message", (e) => { if (e.origin === location.origin && e.data?.art === "bereit" && e.source === wurzel.querySelector(".vorschau iframe")?.contentWindow) vorschau(); });

// ---------- Bedienung ----------
const melde = (t) => { z.meldung = t; };
function geaendert(rubrik) {
  formular(rubrik).geaendert = true;
  const u = wurzel.querySelector(`[data-editor="${rubrik}"] .ungesichert`);
  if (u) u.hidden = false;
  vorschau();
}

wurzel.addEventListener("input", (e) => {
  const { rubrik, feld: name, n } = e.target.dataset;
  if (!rubrik || !name) return;
  const i = formular(rubrik).inhalt, w = e.target.value;
  if (n !== undefined) i.tipps[Number(n)][name] = w;
  else i[name] = name === "auswahl" ? w.split("\n") : w;
  geaendert(rubrik);
});

wurzel.addEventListener("change", async (e) => {
  if (e.target.id !== "foto" || !e.target.files[0]) return;
  const fehler = wurzel.querySelector('[data-editor="gruss"] .fehler'), f = formular("gruss");
  try {
    const daten = await fotoLesen(e.target.files[0]);
    // Erst beim Speichern geht das Foto in die Datenbank.
    const id = `neu-${crypto.randomUUID()}`;
    z.bilder.set(id, daten);
    f.inhalt.bild = id; f.geaendert = true;
    zeichnen();
  } catch (x) { fehler.textContent = x.message.startsWith("Das Foto") ? x.message : "Dieses Foto lässt sich nicht lesen. JPEG oder PNG klappt."; }
});

const TUN = {
  app: (b) => { z.app = b.dataset.app; z.orte = null; zeichnen(); },
  ansicht: (b) => { z.ansicht = b.dataset.ansicht; z.orte = null; window.scrollTo(0, 0); zeichnen(); },
  tag: (b) => { z.tag = b.dataset.tag; zeichnen(); },
  oeffnen: (b) => { z.tag = b.dataset.tag; z.ansicht = "inhalte"; zeichnen(); },
  fotoWeg: () => { formular("gruss").inhalt.bild = null; geaendert("gruss"); zeichnen(); },
  tippNeu: () => { formular("region").inhalt.tipps.push({ titel: "", wann: "", ort: "", text: "", link: "" }); zeichnen(); },
  tippWeg: (b) => { formular("region").inhalt.tipps.splice(Number(b.dataset.n), 1); geaendert("region"); zeichnen(); },
  async speichern(b) {
    const { rubrik, status } = b.dataset, f = formular(rubrik), p = pruefen(rubrik, f.inhalt);
    if (p.fehler) throw new Error(p.fehler);
    if (rubrik === "gruss" && p.inhalt.bild?.startsWith("neu-")) {
      const daten = z.bilder.get(p.inhalt.bild), id = await z.speicher.bildNeu(daten);
      z.bilder.set(id, daten);
      p.inhalt.bild = f.inhalt.bild = id;
    }
    const auch = rubrik === "gruss" && wurzel.querySelector("#auch")?.checked;
    const ziele = auch ? Object.keys(APPS).filter((a) => APPS[a].rubriken.includes(rubrik)) : [z.app];
    const belegt = ziele.find((a) => a !== z.app && satz(rubrik, a));
    if (belegt && !confirm(`${APPS[belegt].name} hat an diesem Tag schon einen Gruß. Ersetzen?`)) return;
    for (const app of ziele) {
      await z.speicher.inhaltSetzen({ app, rubrik, tag: z.tag, inhalt: p.inhalt, status, quelle: f.geaendert ? "hand" : satz(rubrik)?.quelle ?? "hand" });
      z.formulare.delete(schl(rubrik, app));
    }
    melde(status === "bereit" ? `Freigegeben für ${ziele.map((a) => APPS[a].name).join(" und ")}.` : "Entwurf gespeichert.");
    await laden();
  },
  async inhaltWeg(b) {
    if (!confirm("Diesen Inhalt entfernen? Das lässt sich nicht rückgängig machen.")) return;
    await z.speicher.inhaltWeg(b.dataset.id);
    z.formulare.delete(schl(b.dataset.rubrik));
    melde("Entfernt."); await laden();
  },
  async bestellen(b) {
    const r = b.dataset.rubrik;
    if (r === "region" && !z.d.einstellungen[z.app].ort) throw new Error("Für die Suche fehlt noch der Ort. Du stellst ihn unter „Einstellungen“ ein.");
    await z.speicher.auftragNeu({ app: z.app, rubrik: r, tag: z.tag, text: wurzel.querySelector(`#b-${r}`).value });
    melde("Auftrag angelegt."); await laden();
  },
  async auftragWeg(b) { await z.speicher.auftragWeg(b.dataset.id); melde("Auftrag entfernt."); await laden(); },
  async erledigt(b) { await z.speicher.erledigt(b.dataset.id, b.dataset.wert === "true"); await laden(); },
  async ortSuchen() { const n = wurzel.querySelector("#e-ort").value.trim(); if (!n) return; const werte = einstLesen(); z.orte = await orteSuchen(n); z.d.einstellungen[z.app] = werte; zeichnen(); },
  ortWahl: (b) => { z.d.einstellungen[z.app] = { ...einstLesen(), ort: z.orte[Number(b.dataset.n)] }; z.orte = null; zeichnen(); melde(""); },
};

const einstLesen = () => ({ ...z.d.einstellungen[z.app], anrede: wurzel.querySelector("#e-anrede").value.trim(), absender: wurzel.querySelector("#e-absender").value.trim(), themen: wurzel.querySelector("#e-themen").value.trim(), auto: wurzel.querySelector("#e-auto").checked });

wurzel.addEventListener("click", async (e) => {
  const b = e.target.closest("[data-tun]");
  if (!b) return;
  const ort = b.closest(".editor, form, .schmal");
  b.disabled = true;
  try { await TUN[b.dataset.tun](b); }
  catch (x) { const f = ort?.querySelector(".fehler"); if (f) f.textContent = x.message; else { melde(x.message); zeichnen(); } }
  b.disabled = false;
});

wurzel.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (e.target.id !== "einst") return;
  try { await z.speicher.einstellungen(z.app, einstLesen()); melde("Gespeichert."); await laden(); }
  catch (x) { e.target.querySelector(".fehler").textContent = x.message; }
});

window.addEventListener("beforeunload", (e) => { if ([...z.formulare.values()].some((f) => f.geaendert)) e.preventDefault(); });

// ---------- Zugang ----------
function frageCode(fehler = "") {
  wurzel.innerHTML = `<form class="zugang"><h1>Panel-Code</h1><p>Er steht in eltern_apps/.geheim/zugang.txt auf deinem Laptop.</p><input id="code" autocomplete="off" spellcheck="false" aria-label="Panel-Code" placeholder="XXXXX-XXXXX-XXXXX-XXXXX"><p class="fehler" role="alert">${esc(fehler)}</p><button class="knopf">Öffnen</button></form>`;
  wurzel.querySelector("form").addEventListener("submit", () => {
    const s = schluesselPutzen(wurzel.querySelector("#code").value);
    if (!s) { wurzel.querySelector(".fehler").textContent = "Der Code ist noch nicht vollständig."; return; }
    merken.schreiben(K, s); z.speicher = datenbank(s); laden();
  });
}

if (LOKAL) { z.speicher = probespeicher("mama"); laden(); }
else {
  const m = location.hash.match(/(?:^#|&)k=([^&]+)/), ausLink = m && schluesselPutzen(decodeURIComponent(m[1]));
  if (ausLink) { merken.schreiben(K, ausLink); history.replaceState(null, "", location.pathname); }
  const s = ausLink || merken.lesen(K);
  if (s) { z.speicher = datenbank(s); laden(); } else frageCode();
}
