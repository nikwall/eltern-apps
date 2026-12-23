const D = __DATEN__;
class Component extends DCLogic {
  constructor(props) { super(props); this.state = { n: 0 }; }
  componentWillUnmount() { clearTimeout(this.uhr); }
  zeichne() { this.setState({ n: (this.state.n || 0) + 1 }); }
  modell() {
    const stand = this.props.stand ?? 'plan';
    if (!this.m || this.mStand !== stand) { this.mStand = stand; this.m = this.anfang(stand); }
    return this.m;
  }
  anfang(stand) {
    const m = { plan: {}, ev: {}, neu: {}, versch: {}, alt: {}, weil: {}, ohne: {}, pos: {}, evPos: {}, wartet: null, frage: null, wahl: {}, text: '', gruende: [], sel: { r: 'lektion', d: 0 } };
    for (const R of D.reihen) m.plan[R.key] = D.plan[R.key].slice();
    for (const r of ['kultur', 'konzerte']) m.ev[r] = D.termine[r].map((t) => t.map((e) => ({ id: e[0], wann: e[1] })));
    if (stand === 'ersetzt') {
      const R = D.reihen.find((x) => x.key === 'witz');
      const alt = m.plan.witz[0];
      this.merke(m, R, D.items[alt].titel, ['kenne ich schon'], 'zu lang für den Morgen');
      this.ersetze(m, 'witz', 0, 'kenne ich schon; zu lang für den Morgen');
      this.schiebe(m, 'quiz', 5, 0);
      m.sel = { r: 'witz', d: 0 };
    }
    return m;
  }
  merke(m, R, titel, gruende, text) {
    const alle = gruende.slice();
    if (text) alle.push(text);
    m.gruende.unshift({ app: R.app, appBg: R.appBg, appFg: R.appFg, rubrik: R.name, titel: titel, weil: alle.join('; ') });
  }
  ersetze(m, r, d, weil) {
    const alt = m.plan[r][d];
    let neu = null;
    if (r === 'boston') neu = D.pool.boston[alt] || null;
    else {
      const p = D.pool[r] || [];
      const i = m.pos[r] || 0;
      if (i < p.length) { neu = p[i]; m.pos[r] = i + 1; }
    }
    if (!neu) { m.ohne[alt] = true; return; }
    m.plan[r][d] = neu;
    m.neu[neu] = true;
    m.alt[neu] = D.items[alt].titel;
    m.weil[neu] = weil;
  }
  schiebe(m, r, von, nach) {
    const a = m.plan[r];
    const x = a[von];
    a[von] = a[nach];
    a[nach] = x;
    m.versch[x] = true;
  }
  ersetzeTermin(m, r, d, j, weil) {
    const liste = m.ev[r][d];
    const da = liste.map((e) => e.id);
    const pool = D.termPool[r];
    let i = m.evPos[r + d] || 0;
    while (i < pool.length && da.indexOf(pool[i][0]) >= 0) i++;
    if (i < pool.length) {
      liste[j] = { id: pool[i][0], wann: pool[i][1], neu: true, alt: D.events[liste[j].id].titel, weil: weil };
      m.evPos[r + d] = i + 1;
    } else liste[j] = Object.assign({}, liste[j], { ohne: true });
  }
  waehle(r, d) { if (this.m.wartet) return; this.m.sel = { r: r, d: d }; this.m.frage = null; this.zeichne(); }
  nach(r, von, ziel) {
    if (von === ziel) return;
    this.schiebe(this.m, r, von, ziel);
    this.m.sel = { r: r, d: ziel };
    this.zeichne();
  }
  frage(r, d, j) { const m = this.m; if (m.wartet) return; m.frage = { r: r, d: d, j: j }; m.wahl = {}; m.text = ''; this.zeichne(); }
  abbrechen() { this.m.frage = null; this.zeichne(); }
  umschalten(g) { const m = this.m; m.wahl[g] = !m.wahl[g]; this.zeichne(); }
  tippe(e) { this.m.text = e && e.target ? e.target.value : ''; this.zeichne(); }
  bestaetige() {
    const m = this.m;
    const f = m.frage;
    if (!f) return;
    const R = D.reihen.find((x) => x.key === f.r);
    const gruende = R.gruende.filter((g) => m.wahl[g]);
    const text = (m.text || '').trim();
    if (!gruende.length && !text) return;
    const weil = gruende.concat(text ? [text] : []).join('; ');
    const titel = f.j >= 0 ? D.events[m.ev[f.r][f.d][f.j].id].titel : D.items[m.plan[f.r][f.d]].titel;
    this.merke(m, R, titel, gruende, text);
    m.frage = null;
    m.wartet = f;
    this.zeichne();
    clearTimeout(this.uhr);
    this.uhr = setTimeout(() => {
      if (f.j >= 0) this.ersetzeTermin(m, f.r, f.d, f.j, weil); else this.ersetze(m, f.r, f.d, weil);
      m.wartet = null;
      this.zeichne();
    }, 1400);
  }
  renderVals() {
    const m = this.modell();
    const z = {};
    for (const R of D.reihen) {
      const r = R.key;
      z[r] = {};
      for (let d = 0; d < 7; d++) {
        const id = m.plan[r][d];
        const it = D.items[id] || {};
        const sel = m.sel.r === r && m.sel.d === d;
        const c = {
          titel: it.kurz || it.titel || '', bild: it.bild || '', viertel: it.viertel || '', quelle: it.quelle || '', wer: it.wer || '', art: it.art || '',
          an: sel, ring: sel ? '#1f2326' : 'transparent',
          neu: !!m.neu[id], versch: !!m.versch[id], wartet: !!(m.wartet && m.wartet.r === r && m.wartet.d === d),
          pick: () => this.waehle(r, d)
        };
        if (R.fest) {
          const l = m.ev[r][d];
          for (let j = 0; j < 3; j++) c['e' + j] = D.events[l[j].id].kurz;
          c.neu = l.some((e) => e.neu);
        }
        z[r]['d' + d] = c;
      }
    }
    const r = m.sel.r, d = m.sel.d;
    const R = D.reihen.find((x) => x.key === r);
    const id = m.plan[r][d];
    const it = D.items[id] || {};
    const wartet = !!(m.wartet && m.wartet.r === r && m.wartet.d === d && m.wartet.j < 0);
    const fragt = !!(m.frage && m.frage.r === r && m.frage.d === d);
    const det = {
      app: R.app, appBg: R.appBg, appFg: R.appFg, rubrik: R.name, tag: D.tage[d][1] + (D.tage[d][2] ? ', ' + D.tage[d][2] : ''),
      isMeme: r === 'meme', isBoston: r === 'boston', isForschung: r === 'forschung', isTermine: !!R.fest,
      isWitz: r === 'witz', isQuiz: r === 'quiz', isMusik: r === 'musikb' || r === 'musikm', isHarvard: r === 'harvard', isLektion: r === 'lektion', herkunft: it.herkunft || '',
      ort: it.ort || '', wann: it.wann || '', eintritt: it.eintritt || '',
      titel: it.titel || '', text: it.text || '', bild: it.bild || '', alt: it.alt || '', viertel: it.viertel || '',
      credit: it.credit || '', quelle: it.quelle || '', jahr: it.jahr || '', frage: it.frage || '', wer: it.wer || '',
      spotify: it.spotify ? 'open.spotify.com/track/' + it.spotify : '',
      aufloesung: it.aufloesung || '',
      termineInfo: r === 'kultur' ? 'Drei Kulturtipps für Brigitte rund um Münster, vor allem Ausstellungen.' : 'Drei Konzerte für Martin im Großraum Münster, möglichst Rock und Liedermacher.',
      aktionen: !R.fest, beweglich: !R.fest && !wartet && !fragt, fest: !!R.fest,
      kannAblehnen: !wartet && !fragt && !m.ohne[id] && !m.wartet, wartet: wartet, keinErsatz: !!m.ohne[id],
      istNeu: !!m.neu[id], alt2: m.alt[id] || '', weil2: m.weil[id] || '',
      ablehnen: () => this.frage(r, d, -1)
    };
    for (let i = 0; i < 4; i++) {
      const ok = it.opts && i === it.richtig;
      det['o' + i] = { text: it.opts ? it.opts[i] : '', mark: ok ? 'richtig' : '', bg: ok ? '#e2efe9' : '#f4f4f2' };
    }
    if (R.fest) {
      for (let j = 0; j < 3; j++) {
        const e = m.ev[r][d][j];
        const ev = D.events[e.id];
        const w = !!(m.wartet && m.wartet.r === r && m.wartet.d === d && m.wartet.j === j);
        det['e' + j] = { titel: ev.titel, ort: ev.ort, wann: e.wann, neu: !!e.neu, alt: e.alt || '', weil: e.weil || '', wartet: w, ohne: !!e.ohne,
          kann: !w && !e.ohne && !m.wartet && !fragt, label: 'Ablehnen: ' + ev.titel, weg: () => this.frage(r, d, j) };
      }
    }
    let was = '';
    if (fragt) was = m.frage.j >= 0 ? D.events[m.ev[r][d][m.frage.j].id].titel : (it.titel || '');
    const bereit = fragt && (R.gruende.some((x) => m.wahl[x]) || !!(m.text || '').trim());
    const g = {
      zeigen: fragt, was: was, text: m.text || '', bereit: bereit, nichtBereit: !bereit,
      chips: R.gruende.map((x) => ({ text: x, an: !!m.wahl[x], bg: m.wahl[x] ? '#1f2326' : '#ffffff', fg: m.wahl[x] ? '#ffffff' : '#1f2326', klick: () => this.umschalten(x) })),
      tippe: (e) => this.tippe(e), ok: () => this.bestaetige(), nein: () => this.abbrechen()
    };
    const t = {};
    for (let k = 0; k < 7; k++) {
      const jetzt = k === d;
      t['d' + k] = { an: jetzt, bg: jetzt ? '#1f2326' : '#ffffff', fg: jetzt ? '#ffffff' : '#1f2326', klick: () => this.nach(r, d, k) };
    }
    const liste = m.gruende.slice(0, 5);
    return { z: z, d: det, t: t, g: g, gruende: liste, keineGruende: liste.length === 0, hatGruende: liste.length > 0 };
  }
}
