// Zeigt die Apps mit einer echten, aber nur im Arbeitsspeicher laufenden Datenbank. Nur zum Testen am Laptop.
// Schlüssel: MAMAA-…, PAPAA-…, PANEL-… (siehe S). Aufruf: node probeserver.mjs <Port> <Ordner mit @electric-sql/pglite>
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import { pathToFileURL, fileURLToPath } from "node:url";
import path from "node:path";
const [port, paket] = [Number(process.argv[2]), process.argv[3]];
const { PGlite } = await import(pathToFileURL(createRequire(path.join(paket, "x.js")).resolve("@electric-sql/pglite")).href);
const wurzel = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const S = { mama: "MAMAA-22222-22222-22222", papa: "PAPAA-22222-22222-22222", panel: "PANEL-22222-22222-22222" };

const db = new PGlite();
await db.exec("create role anon; create role authenticated;");
await db.exec(await readFile(path.join(wurzel, "werkzeug/datenbank.sql"), "utf8"));
for (const [r, s] of Object.entries(S)) await db.query("insert into public.ea_zugang values ($1, $2)", [r, createHash("sha256").update(s).digest("hex")]);
await db.exec("set role anon");

const ART = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".webmanifest": "application/manifest+json", ".png": "image/png", ".woff2": "font/woff2" };
createServer(async (q, a) => {
  const ort = decodeURIComponent(new URL(q.url, "http://x").pathname);
  const senden = (code, typ, inhalt) => { a.writeHead(code, { "Content-Type": `${typ}; charset=utf-8`, "Cache-Control": "no-store" }); a.end(inhalt); };
  if (ort.startsWith("/rpc/") && q.method === "POST") {
    let roh = ""; for await (const t of q) roh += t;
    const name = ort.slice(5), werte = JSON.parse(roh);
    if (!/^ea_[a-z_]+$/.test(name) || Object.keys(werte).some((k) => !/^[a-z]+$/.test(k))) return senden(404, "application/json", "{}");
    const k = Object.keys(werte);
    try {
      const r = await db.query(`select to_json(public.${name}(${k.map((x, i) => `${x} => $${i + 1}`).join(", ")})) as w`, k.map((x) => (werte[x] && typeof werte[x] === "object" ? JSON.stringify(werte[x]) : werte[x])));
      return senden(200, "application/json", JSON.stringify(r.rows[0].w));
    } catch (f) { return senden(f.code === "42501" ? 401 : 400, "application/json", JSON.stringify({ code: f.code, message: f.message })); }
  }
  const datei = path.normalize(path.join(wurzel, ort.endsWith("/") ? ort + "index.html" : ort));
  if (!datei.startsWith(wurzel + path.sep) || datei.includes(".geheim")) return senden(404, "text/plain", "");
  try {
    let inhalt = await readFile(datei);
    if (ort === "/gemeinsam/konfig.js") inhalt = inhalt.toString().replace(/DATENBANK = "[^"]+"/, 'DATENBANK = "/rpc/"');
    senden(200, ART[path.extname(datei)] ?? "application/octet-stream", inhalt);
  } catch { senden(404, "text/plain", ""); }
}).listen(port, "127.0.0.1", () => console.log(`Probe mit Datenbank: http://localhost:${port}/panel/`));
