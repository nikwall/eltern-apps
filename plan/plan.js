// Der Plan für die nächsten sieben Tage. Mit werkzeug/plan.py am Laptop zum Ändern, online nur zum Ansehen.
import { APPS, TERMINE, esc, plus, datum, ausgabetag, ersteAb, wann, ladeInhalte } from "../app/kern.js";

const B = "brigitte", M = "martin";
const REIHEN = [
  ["boston", "Boston", "beide", ["Foto schwach", "Ort langweilig", "Text zu dünn", "schon gezeigt"]],
  ["harvard", "Harvard", "beide", ["nicht bedeutend genug", "zu speziell", "an dem Tag zu", "schon gezeigt"]],
  ["lektion", "Lektion", "beide", ["zu banal", "zu kompliziert", "Bild schwach", "Satz zu lang", "nicht für die Eltern"]],
  ["musikb", "Musik", B, ["nicht ihr Geschmack", "zu bekannt", "passt nicht zum Tag"]],
  ["forschung", "Forschung", B, ["langweilig", "zu speziell", "zu kompliziert", "passt nicht zu Brigitte"]],
  ["postkarte", "Postkarte", B, ["nicht witzig", "zu platt", "kenne ich schon", "passt nicht zu Brigitte", "schlecht zu lesen"]],
  ["kultur", "Kultur", B, ["nicht ihr Ding", "zu weit weg", "Termin passt nicht", "schon gezeigt"]],
  ["musikm", "Musik", M, ["nicht sein Geschmack", "zu bekannt", "passt nicht zum Tag"]],
  ["quiz", "Quiz", M, ["zu leicht", "zu schwer", "nicht seine Zeit", "Fakt falsch"]],
  ["witz", "Herrenwitz", M, ["nicht witzig", "zu brav", "zu derb", "Pointe zu schwach", "kenne ich schon"]],
  ["konzerte", "Konzerte", M, ["nicht sein Ding", "zu weit weg", "ausverkauft", "Termin passt nicht"]],
].map(([key, name, app, gruende]) => ({ key, name, app, gruende, fest: key === "harvard" || TERMINE.includes(key) }));
const REIHE = Object.fromEntries(REIHEN.map((r) => [r.key, r]));
const FEST = { "12-24": "Heiligabend", "12-25": "1. Feiertag", "12-26": "2. Feiertag", "12-31": "Silvester", "01-01": "Neujahr", "01-06": "Dreikönig" };
const NOTE = '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24"><path d="M9 18V5l11-2v13" stroke="currentColor" stroke-width="2" fill="none" stroke-linejoin="round"/><circle cx="6" cy="18" r="3" stroke="currentColor" stroke-width="2" fill="none"/><circle cx="17" cy="16" r="3" stroke="currentColor" stroke-width="2" fill="none"/></svg>';

const wurzel = document.getElementById("app");
const z = { S: null, darf: false, tage: [], sel: null, frage: null, laeuft: "", meldung: "", fehler: "" };
const wer = (app) => `<span class="wer ${app}">${app === "beide" ? "Beide" : APPS[app].name}</span>`;
const p = (klasse, text) => (text ? `<p class="${klasse}">${esc(text)}</p>` : "");

async function anfang() {
  try {
    const r = await fetch("/api/zustand", { cache: "no-store" });
    if (!r.ok || !r.headers.get("Content-Type")?.includes("json")) throw new Error("kein Plan-Programm");
    z.S = await r.json(); z.darf = true;
  } catch {
    const D = await ladeInhalte();
    z.S = { inhalte: D, heute: ausgabetag(), gruende: [], offen: [], ungesendet: false, entfernt: [] };
  }
  const morgen = ersteAb(z.S.inhalte, plus(z.S.heute, 1));
  z.tage = Array.from({ length: 7 }, (_, n) => plus(morgen, n));
  z.sel = { r: "boston", t: z.tage[0] };
  zeichne();
}
async function sende(weg, daten, laeuft) {
  if (z.laeuft) return;
  z.laeuft = laeuft; z.meldung = z.fehler = ""; zeichne();
  try {
    const r = await fetch(weg, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(daten) });
    const a = await r.json();
    if (!r.ok) throw new Error(a.fehler || `Fehler ${r.status}`);
    z.S = a; z.meldung = a.meldung ?? ""; z.frage = null;
    if (daten.art === "schieben") z.sel = { r: daten.rubrik, t: daten.nach };
  } catch (f) {
    z.fehler = f instanceof TypeError ? "Das Plan-Programm antwortet nicht. Öffne „Plan“ noch einmal." : f.message;
  }
  z.laeuft = ""; zeichne();
}

// ---------- Raster ----------
const b = (id) => z.S.inhalte.beitraege[id];
const marke = (ids) => {
  const o = z.S.offen.filter((x) => ids.includes(x.id));
  return `${o.some((x) => x.was === "neu") ? '<span class="neu">neu</span>' : ""}${o.some((x) => x.was === "verschoben") ? '<span class="versch">verschoben</span>' : ""}`;
};
function zelle(R, t) {
  const w = z.S.inhalte.plan[t]?.[R.key], ids = [w ?? []].flat(), x = b(ids[0]);
  const an = z.sel.r === R.key && z.sel.t === t;
  let innen = '<span class="leer">Noch offen</span>';
  if (x && TERMINE.includes(R.key)) innen = ids.map((i) => `<span class="k2">${esc(b(i).kurz)}</span>`).join("");
  else if (x) {
    const zusatz = { boston: x.viertel, lektion: x.art, musikb: x.wer, musikm: x.wer }[R.key];
    innen = `${x.bild ? `<img class="${R.key}" src="../bilder/${esc(x.bild)}" alt="" loading="lazy">` : ""}<span class="titel">${R.key.startsWith("musik") ? NOTE : ""}<span class="k3">${esc(x.kurz)}</span></span>${zusatz ? `<span class="zusatz">${esc(zusatz)}</span>` : ""}`;
  }
  const m = marke(ids);
  return `<button class="zelle" data-r="${R.key}" data-t="${t}" aria-pressed="${an}" aria-label="${esc(`${R.name}${R.app === "beide" ? "" : ` ${APPS[R.app].name}`}, ${datum(t)}: ${ids.map((i) => b(i)?.kurz).join(", ") || "noch offen"}`)}">${innen}${m ? `<span class="marken">${m}</span>` : ""}</button>`;
}
function raster() {
  let vorher = "";
  const kopf = z.tage.map((t) => `<div class="tag"><p>${esc(datum(t, { weekday: "short", day: "2-digit", month: "2-digit" }).replace(".,", ""))}</p><p>${FEST[t.slice(5)] ?? ""}</p></div>`).join("");
  return `<div class="rahmen"><div class="raster"><div class="reihe"><div></div>${kopf}</div>${REIHEN.map((R) => {
    const trenner = vorher && vorher !== R.app ? '<hr>' : ""; vorher = R.app;
    return `${trenner}<div class="reihe"><div class="name">${wer(R.app)}<b>${R.name}</b>${R.fest ? "<small>am Datum fest</small>" : ""}</div>${z.tage.map((t) => zelle(R, t)).join("")}</div>`;
  }).join("")}</div></div>`;
}

// ---------- Ausgewählter Beitrag ----------
const kopfzeile = (x) => `<h2>${esc(x.titel)}</h2>`;
const bildDazu = (x) => `<img src="../bilder/${esc(x.bild)}" width="${x.masse[0]}" height="${x.masse[1]}" alt="${esc(x.alt)}">${p("klein", x.credit ?? x.quelle)}`;
const musik = (x) => `${kopfzeile(x)}${p("grau", x.jahr ? `${x.wer} · ${x.jahr}` : x.wer)}${p("", x.text)}<iframe title="Spotify" src="https://open.spotify.com/embed/track/${esc(x.spotify)}?theme=0" height="80" allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" loading="lazy"></iframe>`;
const DETAIL = {
  boston: (x) => `${bildDazu(x)}${kopfzeile(x)}${p("grau", x.viertel)}${p("", x.text)}`,
  harvard: (x) => `${kopfzeile(x)}${p("fett", x.wann)}${p("grau", `${x.ort} · ${x.eintritt}`)}${p("", x.text)}${p("klein", `Quelle: ${x.quelle}`)}`,
  lektion: (x) => `${bildDazu(x)}<h2>${esc(x.text)}</h2>${p("fett", x.herkunft)}`,
  musikb: musik, musikm: musik,
  forschung: (x) => `${kopfzeile(x)}${p("", x.text)}${p("klein", x.quelle)}`,
  postkarte: (x) => bildDazu(x),
  witz: (x) => `${kopfzeile(x)}${p("witz", x.text)}`,
  quiz: (x) => `<h2>${esc(x.frage)}</h2><ol>${x.opts.map((o, i) => `<li class="${i === x.richtig ? "ok" : ""}"><span>${esc(o)}</span>${i === x.richtig ? "<b>richtig</b>" : ""}</li>`).join("")}</ol>${p("", x.aufloesung)}${p("klein", `Aus dem Jahr ${x.jahr}`)}`,
};
const beleg = (x) => (/^https?:\/\//.test(x.beleg ?? "") ? `<p class="klein"><a href="${esc(x.beleg)}" target="_blank" rel="noopener noreferrer">Beleg öffnen</a></p>` : "");
function herkunft(id) {
  const g = z.S.gruende.find((x) => x.ersatz === id);
  return g ? `<p class="klein"><span class="neu">neu</span> Abgelehnt war: ${esc(g.titel)}, weil: ${esc(g.weil)}</p>` : "";
}
function frage(R, id) {
  const f = z.frage, bereit = f.wahl.size || f.text.trim();
  return `<form class="frage" data-id="${esc(id)}"><p class="fett">Warum lehnst du „${esc(b(id).titel)}“ ab?</p><p class="klein">Dein Grund geht in die nächsten Vorschläge ein. Mehrere sind möglich.</p>
    <div class="chips" role="group" aria-label="Gründe">${R.gruende.map((g) => `<button type="button" data-grund="${esc(g)}" aria-pressed="${f.wahl.has(g)}">${esc(g)}</button>`).join("")}</div>
    <label for="eigen">Eigener Grund, wenn du magst</label><input id="eigen" type="text" maxlength="300" value="${esc(f.text)}" placeholder="zum Beispiel: Pointe zu früh verraten" autocomplete="off">
    <div class="knoepfe"><button class="voll" ${bereit && !z.laeuft ? "" : "disabled"}>Ablehnen und ersetzen</button><button type="button" data-tun="abbrechen">Abbrechen</button></div></form>`;
}
function detail() {
  const R = REIHE[z.sel.r], t = z.sel.t, ids = [z.S.inhalte.plan[t]?.[R.key] ?? []].flat(), x = b(ids[0]);
  const apps = R.app === "beide" ? [B, M] : [R.app];
  let innen;
  if (!x) innen = "<p>Hier ist noch nichts eingeplant. Der nächste Lauf füllt den Platz, sonst springt der Vorrat ein.</p>";
  else if (TERMINE.includes(R.key)) {
    innen = `<p class="klein">In der App lässt sich jeder Tipp entfernen, dann rückt ein neuer nach. Was du ablehnst, verschwindet an allen Tagen.</p>${ids.map((id) => `<div class="termin">${p("", wann(b(id), t)?.text)}<p class="fett">${esc(b(id).titel)}</p>${p("grau", b(id).ort)}${beleg(b(id))}${herkunft(id)}${z.frage?.id === id ? frage(R, id) : z.darf ? `<button data-tun="ablehnen" data-id="${esc(id)}" aria-label="Ablehnen: ${esc(b(id).titel)}">Ablehnen …</button>` : ""}</div>`).join("")}`;
  } else {
    const schieben = R.fest || !z.darf ? "" : `<p class="fett">Verschieben auf</p><div class="tage" role="group" aria-label="Verschieben auf">${z.tage.map((d) => `<button data-nach="${d}" aria-pressed="${d === t}" aria-label="${esc(datum(d))}" ${z.laeuft ? "disabled" : ""}>${esc(datum(d, { weekday: "short" }).replace(".", ""))}<br>${Number(d.slice(8))}.</button>`).join("")}</div><p class="klein">Der Beitrag an dem Tag rückt dafür auf diesen Platz.</p>`;
    innen = `${DETAIL[R.key](x)}${beleg(x)}${herkunft(ids[0])}${z.darf ? `<div class="tun">${z.frage ? frage(R, ids[0]) : `${schieben}<button data-tun="ablehnen" data-id="${esc(ids[0])}">Ablehnen …</button>`}</div>` : ""}`;
  }
  return `<section class="detail" aria-label="Ausgewählter Beitrag"><div class="zeile">${wer(R.app)}<b>${R.name}</b><span class="grau">${esc(datum(t))}</span></div>${innen}
    <p class="ansehen">Ganze Ausgabe ansehen: ${apps.map((a) => `<a href="../${a}/?tag=${t}" target="_blank" rel="noopener">${APPS[a].name}</a>`).join(", ")}</p></section>`;
}

function unten() {
  const g = z.S.gruende.slice(0, 6), e = z.S.entfernt.slice(-6).reverse();
  return `<section class="unten"><div><h2>Deine Gründe</h2><p class="klein">Claude richtet die nächsten Vorschläge danach.</p>${g.length ? `<ul>${g.map((x) => `<li>${wer(REIHE[x.rubrik].app)} <b>${REIHE[x.rubrik].name}: ${esc(x.titel)}</b> <span class="grau">weil: ${esc(x.weil)}</span></li>`).join("")}</ul>` : "<p>Noch keine Ablehnung.</p>"}</div>
    <div><h2>In den Apps entfernt</h2>${e.length ? `<ul>${e.map((x) => `<li>${wer(x.app)} <b>${esc(x.titel)}</b></li>`).join("")}</ul>` : "<p>Noch nichts gemeldet.</p>"}</div></section>`;
}
function oben() {
  const n = z.S.offen.length;
  const rechts = !z.darf ? "<p>Hier nur zum Ansehen. Zum Ändern am Laptop „Plan“ im Ordner eltern_apps öffnen.</p>"
    : `<p role="status">${esc(z.fehler || z.laeuft || z.meldung || (n ? `${n} ${n === 1 ? "Änderung ist" : "Änderungen sind"} noch nicht in den Apps.` : z.S.ungesendet ? "Neues ist noch nicht in den Apps." : "Alles ist in den Apps."))}</p>${z.S.ungesendet ? `<button class="voll" data-tun="senden" ${z.laeuft ? "disabled" : ""}>In die Apps schicken</button>` : ""}`;
  return `<header><div><h1>Plan für die nächsten sieben Tage</h1><p>${esc(datum(z.tage[0]))} bis ${esc(datum(z.tage[6]))}. Jeder neue Tag beginnt um 6 Uhr.</p></div><div class="stand ${z.fehler ? "fehler" : ""}">${rechts}</div></header>`;
}
function zeichne() {
  const f = document.activeElement, eigen = f?.id === "eigen" ? f.selectionStart : null, links = wurzel.querySelector(".rahmen")?.scrollLeft ?? 0;
  const merk = f?.dataset?.t ? `[data-r="${f.dataset.r}"][data-t="${f.dataset.t}"]` : f?.dataset?.grund ? `[data-grund="${CSS.escape(f.dataset.grund)}"]` : f?.dataset?.nach ? `[data-nach="${f.dataset.nach}"]` : null;
  wurzel.innerHTML = `${oben()}<div class="spalten"><div class="links">${raster()}${unten()}</div>${detail()}</div>`;
  wurzel.querySelector(".rahmen").scrollLeft = links;
  if (eigen !== null) { const e = document.getElementById("eigen"); e?.focus(); e?.setSelectionRange(eigen, eigen); } else if (merk) wurzel.querySelector(merk)?.focus({ preventScroll: true });
}

wurzel.addEventListener("click", (e) => {
  const k = e.target.closest("button");
  if (!k || z.laeuft) return;
  const d = k.dataset;
  if (d.t) { z.sel = { r: d.r, t: d.t }; z.frage = null; zeichne(); }
  else if (d.nach && d.nach !== z.sel.t) sende("/api/aendern", { art: "schieben", rubrik: z.sel.r, von: z.sel.t, nach: d.nach }, "Wird verschoben …");
  else if (d.grund) { z.frage.wahl.has(d.grund) ? z.frage.wahl.delete(d.grund) : z.frage.wahl.add(d.grund); zeichne(); }
  else if (d.tun === "ablehnen") { z.frage = { id: d.id, wahl: new Set(), text: "" }; zeichne(); wurzel.querySelector(".chips button")?.focus(); }
  else if (d.tun === "abbrechen") { z.frage = null; zeichne(); }
  else if (d.tun === "senden") sende("/api/senden", {}, "Wird geschickt …");
});
wurzel.addEventListener("input", (e) => { if (e.target.id === "eigen") { z.frage.text = e.target.value; const k = wurzel.querySelector(".frage .voll"); k.disabled = !(z.frage.wahl.size || z.frage.text.trim()); } });
wurzel.addEventListener("submit", (e) => {
  e.preventDefault();
  if (z.frage.wahl.size || z.frage.text.trim()) sende("/api/aendern", { art: "ablehnen", id: e.target.dataset.id, tag: z.sel.t, gruende: [...z.frage.wahl, z.frage.text] }, "Ersatz wird eingesetzt …");
});
anfang().catch((f) => { console.error(f); wurzel.innerHTML = '<p class="laden">Der Plan konnte nicht geladen werden. Bitte die Seite neu laden.</p>'; });
