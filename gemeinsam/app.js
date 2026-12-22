// Der Startbildschirm, gemeinsam für beide Apps. Reihenfolge und Rubriken stehen in konfig.js,
// das Aussehen in mama/stil.css und papa/stil.css.
import { APPS } from "./konfig.js";
import { datenbank, probespeicher, KeinZugang } from "./speicher.js";
import { esc, absaetze, sichererLink, tagText, merken, schluesselPutzen, LOKAL } from "./hilfen.js";
import { wetter } from "./wetter.js";

const VORSCHAU = new URLSearchParams(location.search).has("vorschau");
const HERZ = '<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path d="M12 20.500s-7.500-4.700-9.300-9.300C1.500 8 3.400 4.700 6.800 4.700c2.100 0 3.700 1.100 5.200 3 1.500-1.900 3.100-3 5.200-3 3.400 0 5.300 3.300 4.100 6.500-1.800 4.600-9.300 9.300-9.300 9.300z"/></svg>';

export function starte(app) {
  const wurzel = document.getElementById("app");
  const K = { schluessel: `ea_schluessel_${app}`, stand: `ea_stand_${app}`, bild: `ea_bild_${app}`, raetsel: `ea_raetsel_${app}` };
  const z = { speicher: null, stand: null, bild: null, wetter: null, gezeichnet: "", offline: false };

  // ---------- Zugang ----------
  function schluessel() {
    const m = location.hash.match(/(?:^#|&)k=([^&]+)/);
    const ausLink = m && schluesselPutzen(decodeURIComponent(m[1]));
    if (ausLink) { merken.schreiben(K.schluessel, ausLink); return ausLink; }
    return merken.lesen(K.schluessel);
  }

  function frageCode(fehler = "") {
    wurzel.innerHTML = `
      <form class="zugang" id="zugang">
        <h1>Dein persönlicher Code</h1>
        <p>Er besteht aus 20 Zeichen. Du gibst ihn nur einmal ein.</p>
        <input id="code" autocomplete="off" autocapitalize="characters" spellcheck="false" aria-label="Persönlicher Code" placeholder="XXXXX-XXXXX-XXXXX-XXXXX">
        <p class="fehler" role="alert">${esc(fehler)}</p>
        <button class="knopf">Öffnen</button>
      </form>`;
    wurzel.querySelector("#zugang").addEventListener("submit", (e) => {
      e.preventDefault();
      const s = schluesselPutzen(wurzel.querySelector("#code").value);
      if (!s) { wurzel.querySelector(".fehler").textContent = "Der Code ist noch nicht vollständig."; return; }
      merken.schreiben(K.schluessel, s);
      z.speicher = datenbank(s);
      z.stand = null;
      wurzel.innerHTML = '<p class="laden">Einen Moment …</p>';
      laden();
    });
  }

  // ---------- Laden ----------
  async function laden() {
    try {
      const neu = await z.speicher.lesen();
      z.offline = false;
      z.stand = neu;
      if (!LOKAL) merken.schreiben(K.stand, neu);
      const bild = rubrik("gruss")?.inhalt.bild;
      if (bild && z.bild?.id !== bild) {
        const daten = await z.speicher.bild(bild).catch(() => null);
        if (daten) { z.bild = { id: bild, daten }; if (!LOKAL) merken.schreiben(K.bild, z.bild); }
      }
    } catch (e) {
      if (e instanceof KeinZugang) { merken.weg(K.schluessel); merken.weg(K.stand); merken.weg(K.bild); frageCode("Dieser Code passt nicht. Schau noch einmal nach."); return; }
      z.offline = true;
    }
    zeichnen();
    if (z.stand?.einstellungen.ort && APPS[app].rubriken.includes("region")) {
      z.wetter = await wetter(z.stand.einstellungen.ort).catch(() => null);
      zeichnen();
    }
  }

  const rubrik = (name) => z.stand?.inhalte.find((i) => i.rubrik === name);

  // ---------- Darstellung ----------
  function gruss() {
    const h = Number(new Intl.DateTimeFormat("de-DE", { hour: "2-digit", hourCycle: "h23", timeZone: "Europe/Berlin" }).format(new Date()).slice(0, 2));
    return h >= 4 && h < 11 ? "Guten Morgen" : h >= 11 && h < 18 ? "Guten Tag" : "Guten Abend";
  }
  const vom = (i) => (i.tag < z.stand.heute ? `<p class="vom">Vom ${tagText(i.tag, { day: "numeric", month: "long" })}</p>` : "");
  const absender = () => z.stand.einstellungen.absender || "Niklas";

  const DARSTELLUNG = {
    gruss(i) {
      const g = i.inhalt;
      const hatHerz = z.stand.gesendet.some((m) => m.art === "herz" && m.inhalt === i.id) || merken.lesen(`ea_herz_${i.id}`, false);
      const antworten = z.stand.gesendet.filter((m) => m.art === "antwort");
      const foto = g.bild && z.bild?.id === g.bild ? `<figure><img src="${esc(z.bild.daten)}" alt="${esc(g.bildtext || "Foto von heute")}">${g.bildtext ? `<figcaption>${esc(g.bildtext)}</figcaption>` : ""}</figure>` : "";
      return `<section class="gruss" aria-label="Foto und Gruß">${foto}
        <div class="innen">${vom(i)}${g.text ? `<div class="brief">${absaetze(g.text)}</div>` : ""}${g.von ? `<p class="von">${esc(g.von)}</p>` : ""}
          ${antworten.map((m) => `<p class="meine">${esc(m.text)}</p>`).join("")}
          <div class="antwort">
            <button class="herz" data-tun="herz" data-id="${esc(i.id)}" aria-pressed="${hatHerz}" aria-label="Gefällt mir">${HERZ}</button>
            <button class="knopf leicht" data-tun="antworten">${antworten.length ? "Noch etwas schreiben" : `${esc(absender())} antworten`}</button>
          </div>
          <form class="schreiben" data-art="antwort" data-id="${esc(i.id)}" hidden>
            <textarea rows="3" maxlength="2000" aria-label="Deine Antwort"></textarea>
            <p class="fehler" role="alert"></p><button class="knopf">Abschicken</button>
          </form>
        </div></section>`;
    },
    region(i) {
      const ort = z.stand.einstellungen.ort, w = z.wetter;
      const wetterzeile = w ? `<p class="wetter"><b>${w.grad}°</b> <span>${esc(w.wort)}<br>${w.tief}° bis ${w.hoch}°, Regen ${w.regen} %</span></p>` : "";
      return `<section class="region"><div class="innen"><h2>${ort ? `In und um ${esc(ort.name)}` : "In deiner Nähe"}</h2>${wetterzeile}${i ? `${vom(i)}
        <ul>${i.inhalt.tipps.map((t) => {
          const l = sichererLink(t.link);
          return `<li><p class="wann">${esc([t.wann, t.ort].filter(Boolean).join(" · "))}</p><h3>${esc(t.titel)}</h3>${t.text ? `<p>${esc(t.text)}</p>` : ""}${l ? `<a href="${esc(l)}" target="_blank" rel="noopener noreferrer">Mehr dazu</a>` : ""}</li>`;
        }).join("")}</ul>` : ""}</div></section>`;
    },
    raetsel(i) {
      const r = i.inhalt, s = merken.lesen(K.raetsel, {}), offen = s.id === i.id ? s : { id: i.id };
      const geloest = offen.wahl !== undefined || offen.zeigen;
      const auswahl = r.auswahl?.length ? `<div class="auswahl">${r.auswahl.map((a, n) => {
        const art = !geloest ? "" : a === r.loesung ? "richtig" : offen.wahl === n ? "falsch" : "rest";
        return `<button data-tun="wahl" data-n="${n}" class="${art}" ${geloest ? "disabled" : ""}>${esc(a)}${art === "richtig" ? "<span>richtig</span>" : art === "falsch" ? "<span>deine Wahl</span>" : ""}</button>`;
      }).join("")}</div>` : "";
      const urteil = offen.wahl === undefined ? "" : r.auswahl[offen.wahl] === r.loesung ? "Stimmt." : "Nicht ganz.";
      return `<section class="raetsel"><div class="innen"><h2>Rätsel des Tages</h2>${vom(i)}<div class="frage">${absaetze(r.frage)}</div>${auswahl}
        ${geloest ? `<div class="loesung" role="status"><p class="urteil">${urteil ? `<b>${urteil}</b> ` : ""}${r.auswahl?.length ? "" : `<b>${esc(r.loesung)}</b>`}</p>${r.erklaerung ? absaetze(r.erklaerung) : ""}</div>`
          : `${offen.tipp ? `<p class="tipp" role="status">${esc(r.tipp)}</p>` : ""}<div class="reihe">${r.tipp && !offen.tipp ? '<button class="knopf leicht" data-tun="tipp">Tipp</button>' : ""}${r.auswahl?.length ? "" : '<button class="knopf leicht" data-tun="aufloesen">Lösung zeigen</button>'}</div>`}
      </div></section>`;
    },
  };

  function zeichnen() {
    if (!z.stand) { wurzel.innerHTML = '<div class="zugang"><h1>Keine Verbindung</h1><p>Sobald du wieder Internet hast, ist alles da.</p><button class="knopf" data-tun="neu">Noch einmal versuchen</button></div>'; z.gezeichnet = ""; return; }
    const teile = APPS[app].rubriken.map((r) => { const i = rubrik(r); return i || (r === "region" && z.wetter) ? DARSTELLUNG[r](i) : ""; }).join("");
    const wuensche = z.stand.gesendet.filter((m) => m.art === "wunsch");
    const html = `
      <header><p class="datum">${tagText(z.stand.heute)}</p><h1>${gruss()}, ${esc(z.stand.einstellungen.anrede || APPS[app].name)}</h1>${z.offline ? '<p class="hinweis">Gerade ohne Internet. Du siehst den letzten Stand.</p>' : ""}</header>
      ${teile || '<section><div class="innen"><p>Heute ist hier noch nichts. Schau später wieder vorbei.</p></div></section>'}
      <section class="wunsch"><div class="innen"><h2>Was möchtest du hier öfter sehen?</h2>
        ${wuensche.map((m) => `<p class="meine">${esc(m.text)}</p>`).join("")}
        <form class="schreiben" data-art="wunsch"><textarea rows="2" maxlength="2000" aria-label="Dein Wunsch"></textarea><p class="fehler" role="alert"></p><button class="knopf">Abschicken</button></form>
      </div></section>
      ${z.wetter ? '<footer>Wetter: <a href="https://open-meteo.com/" target="_blank" rel="noopener noreferrer">Open-Meteo</a></footer>' : ""}`;
    if (html === z.gezeichnet) return;
    // Wer gerade schreibt, verliert seinen Text nicht, wenn im Hintergrund Neues ankommt.
    const texte = [...wurzel.querySelectorAll("form.schreiben")].map((f) => ({ art: f.dataset.art, text: f.querySelector("textarea").value, offen: !f.hidden, fokus: f.contains(document.activeElement) }));
    wurzel.innerHTML = html;
    z.gezeichnet = html;
    for (const t of texte) {
      const f = wurzel.querySelector(`form[data-art="${t.art}"]`);
      if (!f || (!t.text && !t.fokus)) continue;
      f.hidden = !t.offen; f.querySelector("textarea").value = t.text;
      if (t.fokus) f.querySelector("textarea").focus();
    }
  }

  // ---------- Bedienung ----------
  const raetselMerken = (neu) => { const i = rubrik("raetsel"), s = merken.lesen(K.raetsel, {}); merken.schreiben(K.raetsel, { ...(s.id === i.id ? s : {}), id: i.id, ...neu }); zeichnen(); };

  wurzel.addEventListener("click", async (e) => {
    const b = e.target.closest("[data-tun]");
    if (!b) return;
    const tun = b.dataset.tun;
    if (tun === "neu") { b.disabled = true; laden(); }
    if (tun === "wahl") raetselMerken({ wahl: Number(b.dataset.n) });
    if (tun === "tipp") raetselMerken({ tipp: true });
    if (tun === "aufloesen") raetselMerken({ zeigen: true });
    if (tun === "antworten") { const f = wurzel.querySelector('form[data-art="antwort"]'); f.hidden = !f.hidden; if (!f.hidden) f.querySelector("textarea").focus(); }
    if (tun === "herz" && !VORSCHAU) {
      const an = b.getAttribute("aria-pressed") !== "true", id = b.dataset.id;
      b.setAttribute("aria-pressed", an); b.disabled = true;
      try {
        if (an) { await z.speicher.melden("herz", id); merken.schreiben(`ea_herz_${id}`, true); if (!z.stand.gesendet.some((m) => m.art === "herz" && m.inhalt === id)) z.stand.gesendet.push({ art: "herz", inhalt: id, text: "" }); }
        else { await z.speicher.herzWeg(id); merken.weg(`ea_herz_${id}`); z.stand.gesendet = z.stand.gesendet.filter((m) => !(m.art === "herz" && m.inhalt === id)); }
      } catch { b.setAttribute("aria-pressed", !an); }
      b.disabled = false;
    }
  });

  wurzel.addEventListener("submit", async (e) => {
    const f = e.target.closest("form.schreiben");
    if (!f) return;
    e.preventDefault();
    const feld = f.querySelector("textarea"), text = feld.value.trim(), knopf = f.querySelector("button"), fehler = f.querySelector(".fehler");
    if (!text) { feld.focus(); return; }
    if (VORSCHAU) return;
    knopf.disabled = true; fehler.textContent = "";
    try {
      const id = await z.speicher.melden(f.dataset.art, f.dataset.id ?? null, text);
      z.stand.gesendet.push({ id, art: f.dataset.art, inhalt: f.dataset.id ?? null, text });
      feld.value = ""; feld.blur();
      if (!LOKAL) merken.schreiben(K.stand, z.stand);
      zeichnen();
    } catch { knopf.disabled = false; fehler.textContent = "Das ging nicht raus. Dein Text bleibt stehen, versuch es gleich noch einmal."; }
  });

  // ---------- Start ----------
  if (VORSCHAU) {
    // Das Panel schickt den Stand herein, gespeichert wird hier nichts.
    window.addEventListener("message", (e) => {
      if (e.origin !== location.origin || e.source !== window.parent || e.data?.art !== "stand") return;
      z.stand = e.data.stand; z.bild = e.data.bild; z.wetter = null; zeichnen();
    });
    window.parent.postMessage({ art: "bereit", app }, location.origin);
    return;
  }
  if (LOKAL) { z.speicher = probespeicher(app); laden(); }
  else {
    const s = schluessel();
    if (s) {
      z.speicher = datenbank(s);
      z.stand = merken.lesen(K.stand); z.bild = merken.lesen(K.bild);
      if (z.stand) zeichnen(); // sofort der letzte Stand, der neue kommt gleich
      laden();
    } else frageCode();
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
  }
  document.addEventListener("visibilitychange", () => { if (!document.hidden && z.speicher && z.stand) laden(); });
  setInterval(() => { if (!document.hidden && z.speicher && z.stand) laden(); }, 15 * 60 * 1000);
}
