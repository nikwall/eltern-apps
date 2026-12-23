// Eine Tagesausgabe. Aufbau und Text sind für beide Apps gleich, das Aussehen steht in brigitte/stil.css und martin/stil.css.
import { APPS, esc, plus, datum, istTag, ausgabetag, ersteAb, nummer, wann, termineAm, ersatzTermine, beitragAm, ladeInhalte, merken } from "./kern.js";
import { RUECKKANAL } from "./konfig.js";

const NAV = { boston: "Boston", musikb: "Musik", musikm: "Musik", harvard: "Harvard", lektion: "Lektion", forschung: "Forschung", postkarte: "Karte", kultur: "Kultur", quiz: "Quiz", witz: "Witz", konzerte: "Konzerte" };
const ZAHL = ["", "Ein", "Zwei", "Drei"];
const KREUZ = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" fill="none"/></svg>';

export function starte(app) {
  const wurzel = document.getElementById("app");
  const wunsch = new URLSearchParams(location.search).get("tag");
  const vorschau = istTag(wunsch) ? wunsch : null; // für den Plan: ein bestimmter Tag, ohne etwas zu merken
  const K = { weg: `ea_${app}_entfernt`, quiz: `ea_${app}_quiz`, liste: `ea_${app}_termine`, gemeldet: `ea_${app}_gemeldet` };
  const lesen = (k, sonst) => (vorschau ? sonst : merken.lesen(k, sonst));
  const schreiben = (k, w) => { if (!vorschau) merken.schreiben(k, w); };
  const z = { D: null, tag: null, weg: lesen(K.weg, []), quiz: lesen(K.quiz, {}), liste: null, wartet: -1, leer: false };

  const beitrag = (rubrik, tag = z.tag) => z.D.beitraege[beitragAm(z.D, rubrik, tag)];
  const bild = (b, klasse = "") => `<img class="${klasse}" src="../bilder/${esc(b.bild)}" width="${b.masse[0]}" height="${b.masse[1]}" alt="${esc(b.alt)}">`;
  const p = (klasse, text) => (text ? `<p class="${klasse}">${esc(text)}</p>` : "");

  // ---------- Termine: die drei Plätze bleiben für den Tag stehen, damit beim Entfernen nichts springt ----------
  function plaetze(rubrik) {
    const plan = JSON.stringify(z.D.plan[z.tag]?.[rubrik] ?? null);
    z.liste ??= lesen(K.liste, null);
    if (z.liste?.tag !== z.tag || z.liste.plan !== plan || z.liste.ids.some((id) => !z.D.beitraege[id])) {
      z.liste = { tag: z.tag, plan, ids: termineAm(z.D, rubrik, z.tag, z.weg), neu: [] };
    }
    return z.liste;
  }
  function entferne(rubrik, id) {
    if (z.wartet >= 0) return;
    const l = plaetze(rubrik), i = l.ids.indexOf(id);
    if (i < 0) return;
    z.wartet = i; z.leer = false;
    z.weg = [...new Set([...z.weg, id])];
    schreiben(K.weg, z.weg);
    zeichne();
    melde();
    setTimeout(() => {
      const neu = ersatzTermine(z.D, rubrik, z.tag, [...l.ids, ...z.weg])[0];
      if (neu) { l.ids[i] = neu; l.neu.push(neu); } else { l.ids.splice(i, 1); z.leer = true; }
      z.wartet = -1;
      schreiben(K.liste, l);
      zeichne();
      document.querySelector(`#${rubrik} [data-platz="${Math.min(i, l.ids.length - 1)}"] button`)?.focus({ preventScroll: true });
    }, 1300);
  }
  async function melde() {
    if (!RUECKKANAL || vorschau) return;
    const da = merken.lesen(K.gemeldet, []);
    for (const id of z.weg.filter((x) => !da.includes(x))) {
      try {
        const r = await fetch(RUECKKANAL.adresse + "ea_entfernt_melden", { method: "POST", headers: { apikey: RUECKKANAL.schluessel, "Content-Type": "application/json" }, body: JSON.stringify({ app, beitrag: id }) });
        if (!r.ok) return;
        da.push(id); merken.schreiben(K.gemeldet, da);
      } catch { return; } // ohne Netz: beim nächsten Öffnen
    }
  }

  // ---------- Rubriken ----------
  function musik(b) {
    return `<p class="rubrik">Das Lied zum Tag</p><h2>${esc(b.titel)}</h2>${p("wer", b.jahr ? `${b.wer} · ${b.jahr}` : b.wer)}
      <iframe class="spieler" title="Spotify: ${esc(b.titel)}, ${esc(b.wer)}" src="https://open.spotify.com/embed/track/${esc(b.spotify)}?theme=0" height="152" allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" loading="lazy"></iframe>
      ${p("klein", "Ausschnitt zum Reinhören, über Spotify")}${p("text", b.text)}`;
  }
  function termine(rubrik, kopf, titel) {
    const l = plaetze(rubrik), n = l.ids.length;
    if (!n && !z.leer) return "";
    const eintraege = l.ids.map((id, i) => {
      const e = z.D.beitraege[id];
      if (z.wartet === i) return `<li data-platz="${i}"><p class="wartet" role="status">Ein neuer Vorschlag kommt …</p></li>`;
      return `<li data-platz="${i}"><p class="wann">${esc(wann(e, z.tag)?.text)}${l.neu.includes(id) ? ' <span class="neu">Neu</span>' : ""}</p><h3>${esc(e.titel)}</h3><p class="ort">${esc(e.ort)}</p>
        <button class="entfernen" data-entfernen="${esc(id)}" data-rubrik="${rubrik}" aria-label="Entfernen: ${esc(e.titel)}" ${z.wartet >= 0 ? "disabled" : ""}>${KREUZ}<span>Entfernen</span></button></li>`;
    }).join("");
    return `<p class="rubrik">${kopf}</p><h2>${titel(n)}</h2><ul class="termine">${eintraege}</ul>${z.leer ? '<p class="klein" role="status">Für heute gibt es keinen weiteren Vorschlag.</p>' : ""}`;
  }
  const RUBRIK = {
    boston(b) {
      const morgen = beitrag("boston", plus(z.tag, 1));
      return `${bild(b, "gross")}${p("klein credit", b.credit)}<p class="rubrik">Boston, Stück für Stück · ${esc(b.viertel)}</p><h2>${esc(b.titel)}</h2>${p("text", b.text)}${morgen ? p("morgen", `Morgen: ${morgen.viertel}`) : ""}`;
    },
    musikb: musik,
    musikm: musik,
    harvard: (b) => `<p class="rubrik">Heute in Harvard</p><h2>${esc(b.titel)}</h2>${p("wann", b.wann)}${p("klein", `${b.ort} · ${b.eintritt}`)}${p("text", b.text)}${p("klein", `Quelle: ${b.quelle}`)}`,
    lektion: (b) => `<p class="rubrik">Die Lektion des Tages</p>${bild(b)}${p("satz", b.text)}${p("herkunft", b.herkunft)}${p("klein", b.credit)}`,
    forschung: (b) => `<p class="rubrik">${esc(b.wer)}</p><h2>${esc(b.titel)}</h2>${p("text", b.text)}${p("klein", b.quelle)}`,
    postkarte: (b) => `<p class="rubrik">Die Postkarte des Tages</p>${bild(b)}${p("klein", b.quelle)}`,
    witz: (b) => `<p class="rubrik">Herrenwitz</p><h2>${esc(b.titel)}</h2>${p("witztext", b.text)}`,
    quiz(b) {
      const id = beitragAm(z.D, "quiz", z.tag), wahl = z.quiz[id], geloest = Number.isInteger(wahl);
      const antworten = b.opts.map((t, i) => {
        const art = !geloest ? "" : i === b.richtig ? "richtig" : i === wahl ? "falsch" : "";
        return `<button data-wahl="${i}" data-quiz="${esc(id)}" class="${art}" aria-pressed="${i === wahl}" ${geloest ? 'aria-disabled="true"' : ""}><span>${esc(t)}</span><span class="marke">${art === "richtig" ? "Richtig" : art === "falsch" ? "Getippt" : ""}</span></button>`;
      }).join("");
      return `<p class="rubrik">Quiz · ${esc(b.jahr)}</p><h2>${esc(b.frage)}</h2><div class="antworten" role="group" aria-label="Antworten">${antworten}</div>${geloest ? `<p class="text" role="status">${esc(b.aufloesung)}</p>` : ""}`;
    },
    kultur: () => termine("kultur", "Kultur in Münster", (n) => (n === 1 ? "Ein Tipp für die Woche" : `${ZAHL[n] || "Neue"} Tipps für die Woche`)),
    konzerte: () => termine("konzerte", "Konzerte rund um Münster", (n) => (n === 1 ? "Ein Abend zum Vormerken" : `${ZAHL[n] || "Neue"} Abende zum Vormerken`)),
  };

  function kopf() {
    const nr = nummer(z.D, z.tag), voll = { weekday: "long", day: "numeric", month: "long", year: "numeric" };
    return app === "brigitte"
      ? `<div class="zeile"><span>${esc(datum(z.tag))}</span><span>Jahrgang ${["I", "II", "III", "IV", "V"][Number(z.tag.slice(0, 4)) - Number(z.D.erste.slice(0, 4))] ?? "I"} · Nr. ${nr}</span></div><h1>Brigittes Crimson</h1>`
      : `<div class="zeile"><h1>Martins Postille</h1><p>${esc(datum(z.tag, voll))}</p></div>`;
  }
  // Nur Rubriken, die sich geändert haben, werden neu gezeichnet. So läuft das Lied weiter, wenn man ein Quiz löst.
  function zeichne() {
    const teile = APPS[app].rubriken.map((r) => {
      const b = r === "kultur" || r === "konzerte" ? true : beitrag(r);
      return [r, b ? RUBRIK[r](b) : ""];
    }).filter(([, html]) => html);
    const muster = `${z.tag} ${teile.map(([r]) => r).join(" ")}`;
    if (wurzel.dataset.muster !== muster) {
      wurzel.dataset.muster = muster;
      wurzel.innerHTML = `<header>${kopf()}<nav aria-label="Rubriken">${teile.map(([r]) => `<a href="#${r}">${NAV[r]}</a>`).join("")}</nav></header>
        <main>${teile.map(([r]) => `<section id="${r}"></section>`).join("")}</main><footer><p class="klein">Die nächste Ausgabe erscheint morgen um 6 Uhr.</p></footer>`;
    }
    for (const [r, html] of teile) {
      const s = document.getElementById(r);
      if (s.bisher !== html) { s.innerHTML = html; s.bisher = html; }
    }
  }

  async function lade() {
    try { z.D = await ladeInhalte(); } catch (f) {
      if (z.D) return; // offline: die Ausgabe auf dem Schirm bleibt stehen
      wurzel.innerHTML = '<div class="keinnetz"><h1>Keine Verbindung</h1><p>Sobald wieder Internet da ist, erscheint die Ausgabe.</p><button data-neu>Noch einmal versuchen</button></div>';
      wurzel.dataset.muster = "";
      console.error(f);
      return;
    }
    const tag = vorschau ?? ersteAb(z.D, ausgabetag());
    if (tag !== z.tag) { if (z.tag) window.scrollTo(0, 0); z.tag = tag; z.liste = null; z.leer = false; }
    zeichne();
    melde();
  }

  wurzel.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    if (b.dataset.entfernen) entferne(b.dataset.rubrik, b.dataset.entfernen);
    else if (b.dataset.wahl && !Number.isInteger(z.quiz[b.dataset.quiz])) {
      z.quiz = { ...z.quiz, [b.dataset.quiz]: Number(b.dataset.wahl) };
      schreiben(K.quiz, z.quiz);
      zeichne();
      document.querySelector(`#quiz [data-wahl="${b.dataset.wahl}"]`)?.focus({ preventScroll: true });
    } else if ("neu" in b.dataset) lade();
  });

  // Um 6 Uhr und beim Wiederkommen nachsehen, ob es etwas Neues gibt.
  let zuletzt = Date.now();
  const nachsehen = () => {
    const andererTag = !vorschau && z.D && ersteAb(z.D, ausgabetag()) !== z.tag;
    if (document.visibilityState === "visible" && z.wartet < 0 && (andererTag || Date.now() - zuletzt > 15 * 60000)) { zuletzt = Date.now(); lade(); }
  };
  document.addEventListener("visibilitychange", nachsehen);
  window.addEventListener("pageshow", (e) => { if (e.persisted) nachsehen(); });
  window.addEventListener("online", lade);
  setInterval(nachsehen, 60000);
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
  lade();
}
