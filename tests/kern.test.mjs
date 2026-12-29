// node --test tests/
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { ausgabetag, plus, wann, termineAm, ersatzTermine, beitragAm, nummer, ersteAb, esc, APPS } from "../app/kern.js";
import { geplantAm, termineDamals, fruehereTage, ohneHeute } from "../app/frueher.js";

const D = JSON.parse(readFileSync(new URL("../inhalte/inhalte.json", import.meta.url), "utf8"));

test("Der neue Tag beginnt um 6 Uhr deutscher Zeit, im Winter wie im Sommer", () => {
  assert.equal(ausgabetag(new Date("2026-12-24T04:59:00Z")), "2026-12-23");
  assert.equal(ausgabetag(new Date("2026-12-24T05:00:00Z")), "2026-12-24");
  assert.equal(ausgabetag(new Date("2026-12-31T23:30:00Z")), "2026-12-31");
  assert.equal(ausgabetag(new Date("2027-07-01T03:59:00Z")), "2027-06-30");
  assert.equal(ausgabetag(new Date("2027-07-01T04:00:00Z")), "2027-07-01");
  assert.equal(ausgabetag(new Date("2027-03-28T04:00:00Z")), "2027-03-28"); // Umstellung auf Sommerzeit
  assert.equal(ausgabetag(new Date("2027-10-31T04:59:00Z")), "2027-10-30");
});

test("Termine nennen Heute, Morgen, das Datum und fallen weg, wenn sie vorbei sind", () => {
  const k = { termine: [["2026-12-28", "20 Uhr"], ["2027-01-02", "19 Uhr"]] };
  assert.equal(wann(k, "2026-12-28").text, "Heute, 20 Uhr");
  assert.equal(wann(k, "2026-12-27").text, "Morgen, 20 Uhr");
  assert.equal(wann(k, "2026-12-29").text, "Samstag, 2.1., 19 Uhr");
  assert.equal(wann(k, "2027-01-03"), null);
  const m = { zeiten: { 2: "10 bis 18 Uhr", 6: "11 bis 18 Uhr" }, zu: ["2026-12-26"], sonder: { "2027-01-01": "12 bis 15 Uhr" }, bis: "2027-01-05" };
  assert.equal(wann(m, "2026-12-26").text, "Dienstag, 29.12., 10 bis 18 Uhr");
  assert.equal(wann(m, "2026-12-31").text, "Morgen, 12 bis 15 Uhr");
  assert.equal(wann(m, "2027-01-06"), null);
});

test("Entfernte Termine kommen an keinem Tag wieder, Ersatz ist nie doppelt", () => {
  for (const r of ["kultur", "konzerte"]) for (let n = 0; n < 12; n++) {
    const tag = plus("2026-12-24", n), weg = [];
    for (let i = 0; i < 25; i++) {
      const l = termineAm(D, r, tag, weg);
      assert.equal(new Set(l).size, l.length);
      assert.ok(l.length <= 3 && l.every((id) => !weg.includes(id) && wann(D.beitraege[id], tag)));
      if (!l.length) break;
      weg.push(l[i % l.length]);
    }
  }
});

test("Jede geplante Ausgabe ist voll, und auch ohne Nachschub bleibt sie wochenlang gefüllt", () => {
  for (let n = 0; n < 60; n++) {
    const tag = plus(D.erste, n);
    for (const [app, { rubriken }] of Object.entries(APPS)) for (const r of rubriken) {
      if (r === "kultur" || r === "konzerte") { if (n < 14) assert.ok(termineAm(D, r, tag).length >= 1, `${app} ${tag} ${r}`); continue; }
      const id = beitragAm(D, r, tag);
      if (r !== "harvard") assert.ok(D.beitraege[id], `${app} ${tag} ${r}`);
      if (id) assert.equal(D.beitraege[id].rubrik, r);
    }
  }
});

test("Ohne Nachschub kommt erst der Vorrat, dann Älteres, und nie zweimal hintereinander dasselbe", () => {
  for (const r of ["boston", "musikb", "musikm", "lektion", "forschung", "postkarte", "quiz", "witz"]) {
    let vorher = null;
    for (let n = 0; n < 60; n++) { const id = beitragAm(D, r, plus(D.erste, n)); assert.notEqual(id, vorher, `${r} Tag ${n}`); vorher = id; }
  }
});

test("Nummer und erste Ausgabe", () => {
  assert.equal(nummer(D, D.erste), 1);
  assert.equal(ersteAb(D, plus(D.erste, -5)), D.erste);
  assert.equal(nummer(D, plus(D.erste, 9)), 10);
  assert.equal(esc(`<b a="1">'&`), "&lt;b a=&quot;1&quot;&gt;&#39;&amp;");
});

test("Laptop und App rechnen Termine gleich", () => {
  const py = `import sys, json; sys.path.insert(0, "werkzeug"); import inhalte as I; D = I.lesen()
print(json.dumps({i: [I.moeglich(b, I.plus("2026-12-20", n)) for n in range(70)] for i, b in D["beitraege"].items() if b["rubrik"] in I.TERMINE}))`;
  const aus = JSON.parse(execFileSync("python", ["-c", py], { cwd: new URL("..", import.meta.url), encoding: "utf8" }));
  for (const [id, tage] of Object.entries(aus)) tage.forEach((t, n) => assert.equal(wann(D.beitraege[id], plus("2026-12-20", n))?.tag ?? null, t, `${id} ${n}`));
  assert.ok(ersatzTermine(D, "kultur", "2026-12-26", []).length > 3);
});

test("Eine frühere Ausgabe zeigt nur, was für den Tag geplant war, nie den Vorrat", () => {
  const T = { erste: "2026-12-24", beitraege: { w1: { rubrik: "witz" }, w3: { rubrik: "witz" }, p9: { rubrik: "postkarte" }, k1: { termine: [["2026-12-26", "20 Uhr"]] }, k2: { termine: [["2026-12-25", "19 Uhr"]] }, k3: { immer: true } },
    plan: { "2026-12-23": { witz: "w1" }, "2026-12-24": { witz: "w1" }, "2026-12-25": { witz: "geloescht", konzerte: ["k1"] }, "2026-12-26": { witz: "w3", konzerte: ["k1", "k2", "k3"] }, "2026-12-27": { witz: "w3" } }, pool: { witz: [], postkarte: ["p9"], konzerte: [] } };
  assert.equal(geplantAm(T, "witz", "2026-12-24"), "w1");
  assert.equal(geplantAm(T, "witz", "2026-12-25"), null); // abgelehnt, also Lücke
  assert.equal(geplantAm(T, "postkarte", "2026-12-24"), null);
  assert.equal(beitragAm(T, "postkarte", "2026-12-24"), "p9"); // heute dagegen springt der Vorrat ein
  assert.deepEqual(termineDamals(T, "konzerte", "2026-12-26", ["k3"]), ["k1"]); // k2 war vorbei, k3 entfernt
  assert.equal(wann(T.beitraege.k1, "2026-12-26", true).text, "Samstag, 26.12., 20 Uhr");
  assert.equal(wann(T.beitraege.k1, "2026-12-25", true).text, "Samstag, 26.12., 20 Uhr");
  // nichts vor der ersten Ausgabe, kein leerer Tag, nichts Kommendes
  assert.deepEqual(fruehereTage(T, "martin", "2026-12-27"), ["2026-12-24", "2026-12-26"]);
  assert.deepEqual(fruehereTage(T, "martin", "2026-12-24"), []);
  assert.deepEqual(fruehereTage(T, "brigitte", "2026-12-27"), []);
  assert.equal(ohneHeute("Heute 10 bis 17 Uhr, bei uns 16 bis 23 Uhr"), "10 bis 17 Uhr, bei uns 16 bis 23 Uhr");
  assert.equal(ohneHeute("Heute von Sonnenaufgang bis Sonnenuntergang"), "Von Sonnenaufgang bis Sonnenuntergang");
  assert.equal(ohneHeute("Täglich 9 bis 17 Uhr"), "Täglich 9 bis 17 Uhr");
});
