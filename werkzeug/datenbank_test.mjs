// Prüft datenbank.sql in einem echten Postgres, das nur im Arbeitsspeicher läuft. Dateien fasst der Test nicht an.
// Braucht das Paket @electric-sql/pglite. Aufruf aus einem Ordner mit diesem Paket:
//   node <pfad>/datenbank_test.mjs <pfad>/datenbank.sql
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
const { PGlite } = await import(pathToFileURL(createRequire(process.cwd() + "/").resolve("@electric-sql/pglite")).href);

const db = new PGlite();
const sql = readFileSync(process.argv[2], "utf8");
await db.exec("create role anon; create role authenticated;");
// Wie bei Supabase: anon bekommt zunächst alles, das Skript muss es wieder wegnehmen.
await db.exec("alter default privileges in schema public grant all on tables to anon, authenticated; alter default privileges in schema public grant execute on functions to anon, authenticated;");
await db.exec(sql);
await db.exec(sql); // Wiederholung darf nicht stören
const S = { mama: "TEST-MAMA", papa: "TEST-PAPA", panel: "TEST-PANEL" };
for (const [r, s] of Object.entries(S)) await db.query("insert into public.ea_zugang values ($1, $2)", [r, createHash("sha256").update(s).digest("hex")]);
await db.exec("set role anon");

let gut = 0, schlecht = 0;
const pruefe = (name, ok) => { ok ? gut++ : schlecht++; if (!ok) console.log("FEHLER:", name); };
const f = async (name, werte) => {
  const n = Object.keys(werte);
  const r = await db.query(`select public.${name}(${n.map((k, i) => `${k} => $${i + 1}`).join(", ")}) as w`, Object.values(werte));
  return r.rows[0].w;
};
// Der Aufruf muss scheitern, und zwar mit dem erwarteten Fehlercode, nicht an einem Tippfehler.
const scheitert = async (name, code, p) => {
  try { await p(); pruefe(`${name}: ging durch`, false); } catch (e) { pruefe(`${name}: ${e.code} ${e.message}`, e.code === code); }
};
const ZU = "42501", UNGUELTIG = "22023", REGEL = "23514";

for (const t of ["ea_zugang", "ea_bilder", "ea_inhalte", "ea_rueckmeldungen", "ea_auftraege", "ea_einstellungen"]) {
  await scheitert(`${t} von außen lesen`, ZU, () => db.query(`select * from public.${t}`));
  await scheitert(`${t} von außen leeren`, ZU, () => db.query(`delete from public.${t}`));
}
await scheitert("Prüf-Helfer aufrufen", ZU, () => db.query("select public.ea_rolle('TEST-PANEL')"));
for (const s of ["falsch", "", null]) await scheitert(`Schlüssel ${s}`, ZU, () => f("ea_app_lesen", { schluessel: s }));

const heute = (await db.query("select (now() at time zone 'Europe/Berlin')::date::text as t")).rows[0].t;
const tag = (n) => { const d = new Date(heute + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const P = { schluessel: S.panel };
const jpg = "data:image/jpeg;base64,AAAA";
const b1 = await f("ea_panel_bild", { ...P, daten: jpg }), b2 = await f("ea_panel_bild", { ...P, daten: jpg });
await scheitert("anderes Format als Bild", REGEL, () => f("ea_panel_bild", { ...P, daten: "data:text/html;base64,AAAA" }));
const setze = (app, rubrik, t, inhalt, status = "bereit") => f("ea_panel_inhalt", { ...P, app, rubrik, tag: t, inhalt: JSON.stringify(inhalt), status, quelle: "hand" });
const alt = await setze("mama", "gruss", tag(-1), { text: "gestern" });
const id = await setze("mama", "gruss", tag(0), { text: "heute", bild: b1 });
await setze("mama", "gruss", tag(1), { text: "morgen", bild: b2 });
await setze("mama", "region", tag(0), { tipps: [] }, "entwurf");
await setze("papa", "gruss", tag(-2), { text: "papa alt" });
pruefe("Überschreiben behält die Kennung", id === await setze("mama", "gruss", tag(0), { text: "heute neu", bild: b1 }));

const m = await f("ea_app_lesen", { schluessel: S.mama });
pruefe("Mama sieht genau den heutigen Gruß", m.inhalte.length === 1 && m.inhalte[0].inhalt.text === "heute neu");
pruefe("kein Morgen, kein Entwurf, kein Papa", !/morgen|papa|region/.test(JSON.stringify(m.inhalte)));
const p = await f("ea_app_lesen", { schluessel: S.papa });
pruefe("Papa bekommt den letzten Gruß, wenn heute keiner da ist", p.inhalte[0]?.inhalt.text === "papa alt");
pruefe("Mama darf ihr Bild sehen", (await f("ea_bild", { schluessel: S.mama, bild: b1 })) === jpg);
pruefe("Bild von morgen bleibt zu", (await f("ea_bild", { schluessel: S.mama, bild: b2 })) === null);
pruefe("Papa sieht Mamas Bild nicht", (await f("ea_bild", { schluessel: S.papa, bild: b1 })) === null);

const h1 = await f("ea_melden", { schluessel: S.mama, art: "herz", inhalt: id, text: "" });
pruefe("Herz zählt einmal", h1 === await f("ea_melden", { schluessel: S.mama, art: "herz", inhalt: id, text: "" }));
await f("ea_melden", { schluessel: S.mama, art: "antwort", inhalt: id, text: " Danke! " });
await f("ea_melden", { schluessel: S.papa, art: "wunsch", inhalt: null, text: "Mehr Schach" });
await scheitert("leere Antwort", UNGUELTIG, () => f("ea_melden", { schluessel: S.mama, art: "antwort", inhalt: id, text: "  " }));
await scheitert("Papa antwortet auf Mamas Inhalt", UNGUELTIG, () => f("ea_melden", { schluessel: S.papa, art: "herz", inhalt: id, text: "" }));
pruefe("eigene Nachrichten von heute", (await f("ea_app_lesen", { schluessel: S.mama })).gesendet.length === 2);
await f("ea_herz_weg", { schluessel: S.papa, inhalt: id });
pruefe("Papa nimmt Mamas Herz nicht weg", (await f("ea_app_lesen", { schluessel: S.mama })).gesendet.length === 2);
await f("ea_herz_weg", { schluessel: S.mama, inhalt: id });
pruefe("Herz weg", (await f("ea_app_lesen", { schluessel: S.mama })).gesendet.length === 1);

// Nur der Panel-Schlüssel öffnet die Panel-Funktionen.
const leer = "00000000-0000-0000-0000-000000000000";
for (const s of [S.mama, S.papa, "falsch"]) {
  await scheitert("Panel lesen", ZU, () => f("ea_panel_lesen", { schluessel: s, von: tag(-9) }));
  await scheitert("Inhalt setzen", ZU, () => f("ea_panel_inhalt", { schluessel: s, app: "mama", rubrik: "gruss", tag: tag(0), inhalt: "{}", status: "bereit", quelle: "hand" }));
  await scheitert("Inhalt entfernen", ZU, () => f("ea_panel_inhalt_weg", { schluessel: s, id }));
  await scheitert("Bild ablegen", ZU, () => f("ea_panel_bild", { schluessel: s, daten: jpg }));
  await scheitert("Einstellungen", ZU, () => f("ea_panel_einstellungen", { schluessel: s, app: "mama", daten: "{}" }));
  await scheitert("Abhaken", ZU, () => f("ea_panel_erledigt", { schluessel: s, id: leer, erledigt: true }));
  await scheitert("Auftrag", ZU, () => f("ea_panel_auftrag", { schluessel: s, app: "mama", rubrik: "region", tag: tag(1), text: "x" }));
  await scheitert("Auftrag ändern", ZU, () => f("ea_panel_auftrag_stand", { schluessel: s, id: leer, status: "fertig", ergebnis: "" }));
  await scheitert("Auftrag entfernen", ZU, () => f("ea_panel_auftrag_weg", { schluessel: s, id: leer }));
}
await scheitert("Panel-Schlüssel als App", ZU, () => f("ea_app_lesen", P));
await f("ea_panel_einstellungen", { ...P, app: "mama", daten: JSON.stringify({ anrede: "Mama", themen: "geheim" }) });
pruefe("Themen bleiben im Panel", !JSON.stringify(await f("ea_app_lesen", { schluessel: S.mama })).includes("geheim"));
const a = await f("ea_panel_auftrag", { ...P, app: "mama", rubrik: "region", tag: tag(1), text: "Konzert" });
await f("ea_panel_auftrag_stand", { ...P, id: a, status: "fertig", ergebnis: "ok" });
let pl = await f("ea_panel_lesen", { ...P, von: tag(-1) });
pruefe("Panel sieht alles ab gestern", pl.inhalte.length === 4 && pl.auftraege[0].status === "fertig" && pl.rueckmeldungen.length === 2 && pl.einstellungen.mama.anrede === "Mama");
await f("ea_panel_erledigt", { ...P, id: pl.rueckmeldungen[0].id, erledigt: true });
await f("ea_panel_auftrag_weg", { ...P, id: a });
await f("ea_panel_inhalt_weg", { ...P, id });
pl = await f("ea_panel_lesen", { ...P, von: tag(-1) });
pruefe("Entfernen und Abhaken", pl.inhalte.length === 3 && pl.auftraege.length === 0 && pl.rueckmeldungen.filter((r) => r.erledigt).length === 1);
pruefe("Antwort überlebt den entfernten Inhalt", pl.rueckmeldungen.some((r) => r.art === "antwort" && r.inhalt === null && r.text === "Danke!"));
pruefe("Mama sieht jetzt gestern", (await f("ea_app_lesen", { schluessel: S.mama })).inhalte[0].id === alt);
console.log(`${gut} in Ordnung, ${schlecht} Fehler`);
process.exit(schlecht ? 1 : 0);
