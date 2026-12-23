import json, sys
# Baut Brigittes Crimson (project/Main.dc.html + Mama-lesen) und Martins Postille (project/Papa.dc.html + Papa-geloest).
# Aufruf: python -I werk/apps.py <H_brigitte> <H_martin>
HB, HM = (sys.argv[1:] + ['2600', '2400'])[:2]
B = json.load(open('werk/bilder.json', encoding='utf-8'))
exec(open('werk/inhalt.py', encoding='utf-8').read())

def ev(liste, pool):
    return {'liste': [{'id': e[0], 'wann': e[1]} for e in liste], 'pool': [{'id': e[0], 'wann': e[1]} for e in pool],
            'events': {k: EVENTS[k] for k in sorted(set([e[0] for e in liste + pool]))}}

PLAY = '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24"><path d="M8 5.5v13l10.5-6.5z" fill="currentColor"/></svg>'
PAUSE = '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24"><path d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z" fill="currentColor"/></svg>'
KREUZ = '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" fill="none"/></svg>'

LOGIK = '''class Component extends DCLogic {
  constructor(props) { super(props); this.state = { n: 0 }; }
  componentWillUnmount() { clearTimeout(this.uhr); }
  modell() {
    const stand = this.props.stand ?? '__START__';
    if (!this.m || this.mStand !== stand) {
      this.mStand = stand;
      this.m = { liste: D.liste.map((e) => Object.assign({}, e)), pos: 0, wartet: -1, spielt: false, wahl: -1 };
      if (stand === '__ZWEI__') { __ZWEI_INIT__ }
    }
    return this.m;
  }
  ersetze(m, j) {
    const da = m.liste.map((e) => e.id);
    while (m.pos < D.pool.length && da.indexOf(D.pool[m.pos].id) >= 0) m.pos++;
    if (m.pos < D.pool.length) { m.liste[j] = Object.assign({ neu: true }, D.pool[m.pos]); m.pos++; }
    else m.liste[j] = Object.assign({}, m.liste[j], { leer: true });
  }
  weg(j) {
    const m = this.m;
    if (m.wartet >= 0) return;
    m.wartet = j; this.setState({ n: this.state.n + 1 });
    clearTimeout(this.uhr);
    this.uhr = setTimeout(() => { this.ersetze(m, j); m.wartet = -1; this.setState({ n: this.state.n + 1 }); }, 1300);
  }
  renderVals() {
    const m = this.modell();
    const liste = m.liste.map((e, j) => {
      const x = D.events[e.id];
      return { titel: x.titel, ort: x.ort, wann: e.wann, neu: !!e.neu, leer: !!e.leer, wartet: m.wartet === j, da: m.wartet !== j,
        kann: m.wartet < 0 && !e.leer, label: 'Entfernen: ' + x.titel, weg: () => this.weg(j) };
    });
    const v = { liste: liste, spielt: m.spielt, pausiert: !m.spielt,
      playLabel: (m.spielt ? 'Anhalten: ' : 'Ausschnitt abspielen: ') + D.lied,
      spiel: () => { m.spielt = !m.spielt; this.setState({ n: this.state.n + 1 }); },
      balken: m.spielt ? '40%' : '0%', zeit: m.spielt ? '0:12' : '0:00' };
    __EXTRA__
    return v;
  }
}'''

def seite(titel, fonts, css, body, logik, props, H):
    return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>{titel}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fonts}&amp;display=swap">
<style>
body{{margin:0}}
{css}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{props}'>
{logik}
</script>
</body>
</html>
'''

def huelle(titel, name, stand, H):
    return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>{titel}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
body{{margin:0}}
</style>
</helmet>
<dc-import name="{name}" stand="{stand}" hint-size="390px,{H}px"></dc-import>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":390,"height":{H}}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''

# ====================== Brigittes Crimson ======================
CR, NAVY, TXT, GRAU, LINIE = '#a70003', '#141b2d', '#1a1a1a', '#595959', '#d6d6d6'
SANS = "'Libre Franklin', Arial, sans-serif"
SERIF = "'Crimson Pro', Georgia, serif"
KICK = f'margin: 0; font-family: {SANS}; font-size: 13px; font-weight: 600; color: {CR}'
H2 = f'margin: 0; font-family: {SERIF}; font-size: 29px; line-height: 1.12; font-weight: 600; color: {NAVY}'
TXTS = f'margin: 0; font-family: {SERIF}; font-size: 20px; line-height: 1.42; color: {TXT}'
KLEIN = f'margin: 0; font-family: {SANS}; font-size: 13px; line-height: 1.4; color: {GRAU}'
SEK = f'display: flex; flex-direction: column; gap: 10px; padding: 22px 16px; border-bottom: 1px solid {LINIE}'
k1, b1, f1, s1, h1, l1 = I['p6'], I['b1'], I['f1'], I['sb1'], I['h1'], I['i1']

nav = ''.join(f'<a href="#{a}" style="display: inline-flex; align-items: center; min-height: 44px; padding: 0 2px; color: {TXT}; text-decoration: none">{t}</a>' for a, t in [('boston', 'Boston'), ('musik', 'Musik'), ('harvard', 'Harvard'), ('lektion', 'Lektion'), ('forschung', 'Forschung'), ('karte', 'Karte'), ('kultur', 'Kultur')])

def termine(fs, akz, linie, tag_neu, knopf):
    return f'''<div style="display: flex; flex-direction: column; border-bottom: 1px solid {linie}">
<sc-for list="{{{{ liste }}}}" as="t" hint-placeholder-count="3">
<div style="display: flex; flex-direction: column; gap: 4px; padding: 14px 0; border-top: 1px solid {linie}">
<sc-if value="{{{{ t.wartet }}}}" hint-placeholder-val="{{{{ false }}}}"><p role="status" style="margin: 0; padding: 14px 0; font-family: {fs['sans']}; font-size: 15px; font-style: italic; color: {fs['grau']}">Ein neuer Vorschlag kommt …</p></sc-if>
<sc-if value="{{{{ t.da }}}}" hint-placeholder-val="{{{{ true }}}}">
<p style="margin: 0; display: flex; flex-wrap: wrap; align-items: center; gap: 8px; font-family: {fs['sans']}; font-size: 14px; font-weight: 600; color: {akz}"><span>{{{{ t.wann }}}}</span><sc-if value="{{{{ t.neu }}}}" hint-placeholder-val="{{{{ false }}}}">{tag_neu}</sc-if></p>
<h3 style="margin: 0; font-family: {fs['titel']}; font-size: {fs['h3']}; line-height: 1.2; font-weight: {fs['h3w']}; color: {fs['h3c']}">{{{{ t.titel }}}}</h3>
<p style="margin: 0; font-family: {fs['ort']}; font-size: {fs['orts']}; line-height: 1.4; color: {fs['ortc']}">{{{{ t.ort }}}}</p>
<sc-if value="{{{{ t.kann }}}}" hint-placeholder-val="{{{{ true }}}}"><button onClick="{{{{ t.weg }}}}" aria-label="{{{{ t.label }}}}" style="{knopf}">{KREUZ}<span>Entfernen</span></button></sc-if>
<sc-if value="{{{{ t.leer }}}}" hint-placeholder-val="{{{{ false }}}}"><p style="margin: 4px 0 0; font-family: {fs['sans']}; font-size: 14px; color: {fs['grau']}">Für heute gibt es keinen weiteren Vorschlag.</p></sc-if>
</sc-if>
</div>
</sc-for>
</div>'''

def spieler(bg, fg, sub, knopfbg, knopffg, sans, lied, wer, jahr, balkenbg, balkenfg):
    jw = f'{wer} · {jahr}' if jahr else wer
    return f'''<div style="display: flex; flex-direction: column; gap: 12px; padding: 14px; background: {bg}; color: {fg}; border-radius: 10px">
<div style="display: flex; align-items: center; gap: 14px">
<button onClick="{{{{ spiel }}}}" aria-label="{{{{ playLabel }}}}" style="flex: none; display: flex; align-items: center; justify-content: center; width: 52px; height: 52px; padding: 0; border: none; border-radius: 26px; background: {knopfbg}; color: {knopffg}; cursor: pointer"><sc-if value="{{{{ pausiert }}}}" hint-placeholder-val="{{{{ true }}}}">{PLAY}</sc-if><sc-if value="{{{{ spielt }}}}" hint-placeholder-val="{{{{ false }}}}">{PAUSE}</sc-if></button>
<div style="display: flex; flex-direction: column; gap: 2px; min-width: 0">
<p style="margin: 0; font-family: {sans}; font-size: 18px; line-height: 1.2; font-weight: 700">{lied}</p>
<p style="margin: 0; font-family: {sans}; font-size: 14px; color: {sub}">{jw}</p>
</div>
</div>
<div style="display: flex; align-items: center; gap: 10px; font-family: {sans}; font-size: 12px; color: {sub}">
<span>{{{{ zeit }}}}</span>
<div style="flex: 1; height: 4px; border-radius: 2px; background: {balkenbg}"><div style="width: {{{{ balken }}}}; height: 4px; border-radius: 2px; background: {balkenfg}"></div></div>
<span>30 Sekunden, Spotify</span>
</div>
</div>'''

KNOPF_B = f'align-self: flex-start; display: inline-flex; align-items: center; gap: 6px; min-height: 44px; margin-top: 6px; padding: 0 14px; border: 1px solid {TXT}; border-radius: 4px; background: #ffffff; color: {TXT}; font-family: {SANS}; font-size: 15px; font-weight: 500; cursor: pointer'
NEU_B = f'<span style="padding: 1px 7px; border: 1px solid {NAVY}; border-radius: 3px; font-size: 12px; font-weight: 600; color: {NAVY}">Neu</span>'
fsB = {'sans': SANS, 'grau': GRAU, 'titel': SERIF, 'h3': '23px', 'h3w': '600', 'h3c': NAVY, 'ort': SERIF, 'orts': '18px', 'ortc': '#3d3d3d'}

brigitte = f'''<div style="width: 390px; height: {HB}px; box-sizing: border-box; padding-top: 44px; overflow: hidden; background: #ffffff; color: {TXT}">
<header style="padding: 0 16px">
<div style="display: flex; justify-content: space-between; gap: 8px; padding-bottom: 10px; border-bottom: 1px solid {TXT}; font-family: {SANS}; font-size: 12px; font-weight: 500; letter-spacing: 0.04em; text-transform: uppercase">
<span>{HEUTE}</span><span>Jahrgang I · Nr. 2</span>
</div>
<h1 style="margin: 0; padding: 16px 0 14px; text-align: center; font-family: {SERIF}; font-size: 47px; line-height: 1; font-weight: 500; color: {CR}; letter-spacing: -0.01em">Brigittes Crimson</h1>
<nav aria-label="Rubriken" style="display: flex; justify-content: space-between; border-top: 1px solid {TXT}; border-bottom: 1px solid {TXT}; font-family: {SANS}; font-size: 13px; font-weight: 500">{nav}</nav>
</header>
<section id="boston" style="{SEK}">
<p style="{KICK}">Boston, Stück für Stück · {b1['viertel']}</p>
<h2 style="{H2}">{b1['titel']}</h2>
<img src="{b1['bild']}" alt="{b1['titel']} in Boston, ein dunkles Holzhaus mit Sprossenfenstern" style="display: block; width: 358px; height: 279px; object-fit: cover">
<p style="{KLEIN}">{b1['credit']}</p>
<p style="{TXTS}">{b1['text']}</p>
<p style="margin: 0; font-family: {SANS}; font-size: 14px; font-weight: 600; color: {NAVY}">Morgen: Charlestown</p>
</section>
<section id="musik" style="{SEK}">
<p style="{KICK}">Das Lied zum Tag</p>
{spieler(NAVY, '#ffffff', '#c9cfdb', '#ffffff', CR, SANS, s1['titel'], s1['wer'], s1['jahr'], '#3a4358', '#ffffff')}
<p style="{TXTS}">{s1['text']}</p>
</section>
<section id="harvard" style="{SEK}">
<p style="{KICK}">Heute in Harvard</p>
<h2 style="{H2}">{h1['titel']}</h2>
<p style="margin: 0; font-family: {SANS}; font-size: 15px; font-weight: 600; color: {NAVY}">{h1['wann']}</p>
<p style="{KLEIN}">{h1['ort']} · {h1['eintritt']}</p>
<p style="{TXTS}">{h1['text']}</p>
<p style="{KLEIN}">Quelle: {h1['quelle']}</p>
</section>
<section id="lektion" style="{SEK}">
<p style="{KICK}">Die Lektion des Tages</p>
<img src="{l1['bild']}" alt="{l1['alt']}" style="display: block; width: 358px; height: auto">
<p style="margin: 0; font-family: {SERIF}; font-size: 23px; line-height: 1.32; font-weight: 500; color: {NAVY}">{l1['text']}</p>
<p style="margin: 0; font-family: {SANS}; font-size: 14px; line-height: 1.4; font-weight: 600; color: {NAVY}">{l1['herkunft']}</p>
<p style="{KLEIN}">{l1['credit']}</p>
</section>
<section id="forschung" style="{SEK}">
<p style="{KICK}">{f1['wer']}</p>
<h2 style="{H2}">{f1['titel']}</h2>
<p style="{TXTS}">{f1['text']}</p>
<p style="{KLEIN}">{f1['quelle']}</p>
</section>
<section id="karte" style="{SEK}">
<p style="{KICK}">Die Postkarte des Tages</p>
<img src="{k1['bild']}" alt="{k1['alt']}" style="display: block; width: 358px; height: 357px; object-fit: cover">
<p style="{KLEIN}">{k1['quelle']}</p>
</section>
<section id="kultur" style="{SEK}; border-bottom: none">
<p style="{KICK}">Kultur in Münster</p>
<h2 style="{H2}">Drei Tipps für die Woche</h2>
{termine(fsB, CR, LINIE, NEU_B, KNOPF_B)}
<p style="{KLEIN}">Picasso-Museum und LWL-Museum sind am 24., 25. und 31. Dezember zu, am 26. offen.</p>
</section>
<footer style="padding: 18px 16px 32px; border-top: 1px solid {TXT}; text-align: center">
<p style="{KLEIN}">Die nächste Ausgabe erscheint morgen um 6 Uhr.</p>
</footer>
</div>'''

DB = ev(HEUTE_KULTUR, HEUTE_KULTUR_POOL); DB['lied'] = s1['titel'] + ' von ' + s1['wer']
logB = ('const D = ' + json.dumps(DB, ensure_ascii=False) + ';\n' + LOGIK).replace('__START__', 'morgens').replace('__ZWEI__', 'entfernt') \
    .replace('__ZWEI_INIT__', 'this.m.liste[2] = Object.assign({ neu: true }, D.pool[0]); this.m.pos = 1; this.m.spielt = true;').replace('__EXTRA__', '')
FB = 'family=Crimson+Pro:wght@400;500;600;700&amp;family=Libre+Franklin:wght@400;500;600;700'
open('project/Main.dc.html', 'w', encoding='utf-8', newline='\n').write(seite('Brigittes Crimson', FB, f'a:hover{{color:{CR}}}', brigitte, logB,
    '{"stand":{"editor":"enum","options":["morgens","entfernt"],"default":"morgens"},"$preview":{"width":390,"height":' + HB + '}}', HB))
open('project/Mama-lesen.dc.html', 'w', encoding='utf-8', newline='\n').write(huelle('Brigittes Crimson: Tipp entfernt', 'Main', 'entfernt', HB))

# ====================== Martins Postille ======================
BLAU, BLAU2, OR, T2, G2, BG2 = '#003a5a', '#004a73', '#f18825', '#1d1d1d', '#4d4d4d', '#ededed'
FIG = "Figtree, Arial, sans-serif"
SSF = "'Source Serif 4', Georgia, serif"
KICK2 = f'margin: 0; font-family: {FIG}; font-size: 12px; font-weight: 700; letter-spacing: 0.04em; text-transform: uppercase; color: {BLAU}'
H22 = f'margin: 0; font-family: {FIG}; font-size: 24px; line-height: 1.18; font-weight: 800; color: {T2}'
KAR = 'display: flex; flex-direction: column; gap: 10px; padding: 18px 16px; background: #ffffff'
TX2 = f'margin: 0; font-family: {FIG}; font-size: 18px; line-height: 1.45; color: {T2}'
KL2 = f'margin: 0; font-family: {FIG}; font-size: 13px; line-height: 1.4; color: {G2}'
w1, q1, s2, h1, l1 = I['w1'], I['q1'], I['sm1'], I['h1'], I['i1']
nav2 = ''.join(f'<a href="#{a}" style="display: inline-flex; align-items: center; min-height: 44px; padding: 0 2px; color: #ffffff; text-decoration: none; border-bottom: 3px solid {OR if i == 0 else "transparent"}; box-sizing: border-box">{t}</a>' for i, (a, t) in enumerate([('boston2', 'Boston'), ('musik2', 'Musik'), ('harvard2', 'Harvard'), ('lektion2', 'Lektion'), ('quiz', 'Quiz'), ('witz', 'Witz'), ('konzerte', 'Konzerte')]))
KNOPF_M = f'align-self: flex-start; display: inline-flex; align-items: center; gap: 6px; min-height: 44px; margin-top: 6px; padding: 0 14px; border: 1.5px solid {T2}; border-radius: 0; background: #ffffff; color: {T2}; font-family: {FIG}; font-size: 15px; font-weight: 700; cursor: pointer'
NEU_M = f'<span style="padding: 1px 7px; background: {BLAU}; font-size: 12px; font-weight: 700; color: #ffffff">Neu</span>'
fsM = {'sans': FIG, 'grau': G2, 'titel': FIG, 'h3': '20px', 'h3w': '800', 'h3c': T2, 'ort': FIG, 'orts': '16px', 'ortc': '#333333'}

martin = f'''<div style="width: 390px; height: {HM}px; box-sizing: border-box; overflow: hidden; background: {BG2}; color: {T2}; font-family: {FIG}">
<header style="background: {BLAU}; color: #ffffff">
<div style="padding: 52px 16px 12px; display: flex; flex-direction: column; gap: 4px">
<h1 style="margin: 0; font-family: {FIG}; font-size: 31px; line-height: 1; font-weight: 800; letter-spacing: -0.01em">Martins Postille</h1>
<p style="margin: 0; font-size: 14px; color: #d3e2ec">{HEUTE} 2026</p>
</div>
<nav aria-label="Rubriken" style="display: flex; justify-content: space-between; padding: 0 16px; background: {BLAU2}; font-size: 14px; font-weight: 700">{nav2}</nav>
</header>
<div style="display: flex; flex-direction: column; gap: 10px; padding: 10px 0 0">
<section id="boston2" style="{KAR}; padding-top: 0">
<img src="{b1['bild']}" alt="{b1['titel']} in Boston, ein dunkles Holzhaus mit Sprossenfenstern" style="display: block; width: 390px; height: 304px; margin: 0 -16px; object-fit: cover">
<p style="{KL2}">{b1['credit']}</p>
<p style="{KICK2}">Boston, Stück für Stück · {b1['viertel']}</p>
<h2 style="{H22}">{b1['titel']}</h2>
<p style="{TX2}">{b1['text']}</p>
<p style="margin: 0; font-size: 15px; font-weight: 700; color: {BLAU}">Morgen: Charlestown</p>
</section>
<section id="musik2" style="{KAR}">
<p style="{KICK2}">Das Lied zum Tag</p>
{spieler(BLAU, '#ffffff', '#d3e2ec', OR, BLAU, FIG, s2['titel'], s2['wer'], s2['jahr'], '#2b5d7a', OR)}
<p style="{TX2}">{s2['text']}</p>
</section>
<section id="harvard2" style="{KAR}">
<p style="{KICK2}">Heute in Harvard</p>
<h2 style="{H22}">{h1['titel']}</h2>
<p style="margin: 0; font-size: 15px; font-weight: 700; color: {BLAU}">{h1['wann']}</p>
<p style="{KL2}">{h1['ort']} · {h1['eintritt']}</p>
<p style="{TX2}">{h1['text']}</p>
<p style="{KL2}">Quelle: {h1['quelle']}</p>
</section>
<section id="lektion2" style="{KAR}">
<p style="{KICK2}">Die Lektion des Tages</p>
<img src="{l1['bild']}" alt="{l1['alt']}" style="display: block; width: 358px; height: auto">
<p style="margin: 0; font-family: {FIG}; font-size: 20px; line-height: 1.35; font-weight: 700; color: {T2}">{l1['text']}</p>
<p style="margin: 0; font-size: 15px; line-height: 1.4; font-weight: 700; color: {BLAU}">{l1['herkunft']}</p>
<p style="{KL2}">{l1['credit']}</p>
</section>
<section id="quiz" style="{KAR}">
<p style="{KICK2}">Quiz · {q1['jahr']}</p>
<h2 style="{H22}">{q1['frage']}</h2>
<div role="group" aria-label="Antworten" style="display: flex; flex-direction: column; gap: 8px">
<sc-for list="{{{{ antworten }}}}" as="a" hint-placeholder-count="4">
<button onClick="{{{{ a.waehle }}}}" aria-pressed="{{{{ a.gewaehlt }}}}" style="display: flex; justify-content: space-between; align-items: center; gap: 8px; min-height: 50px; padding: 0 14px; border: 1.5px solid {{{{ a.rand }}}}; background: {{{{ a.bg }}}}; color: {{{{ a.fg }}}}; text-align: left; font-family: {FIG}; font-size: 17px; font-weight: 600; cursor: pointer"><span>{{{{ a.text }}}}</span><span style="font-size: 13px; font-weight: 700">{{{{ a.mark }}}}</span></button>
</sc-for>
</div>
<sc-if value="{{{{ geloest }}}}" hint-placeholder-val="{{{{ false }}}}"><p role="status" style="{TX2}">{q1['aufloesung']}</p></sc-if>
</section>
<section id="witz" style="{KAR}">
<p style="{KICK2}">Herrenwitz</p>
<h2 style="{H22}">{w1['titel']}</h2>
<p style="margin: 0; font-family: {SSF}; font-size: 20px; line-height: 1.5; color: {T2}">{w1['text']}</p>
</section>
<section id="konzerte" style="{KAR}">
<p style="{KICK2}">Konzerte rund um Münster</p>
<h2 style="{H22}">Drei Abende in den nächsten Tagen</h2>
{termine(fsM, BLAU, '#d1d1d1', NEU_M, KNOPF_M)}
</section>
<footer style="padding: 16px 16px 32px; text-align: center">
<p style="{KL2}">Die nächste Ausgabe erscheint morgen um 6 Uhr.</p>
</footer>
</div>
</div>'''

DM = ev(HEUTE_KONZERTE, HEUTE_KONZERTE_POOL); DM['lied'] = s2['titel'] + ' von ' + s2['wer']; DM['opts'] = q1['opts']; DM['richtig'] = q1['richtig']
EXTRA = '''const r = D.richtig;
    v.geloest = m.wahl >= 0;
    v.antworten = D.opts.map((t, i) => {
      const ok = v.geloest && i === r, falsch = v.geloest && i === m.wahl && i !== r;
      return { text: t, gewaehlt: i === m.wahl, waehle: () => { if (m.wahl < 0) { m.wahl = i; this.setState({ n: this.state.n + 1 }); } },
        bg: ok ? '#003a5a' : (falsch ? '#d1d1d1' : '#ffffff'), fg: ok ? '#ffffff' : '#1d1d1d', rand: ok ? '#003a5a' : '#1d1d1d',
        mark: ok ? 'Richtig' : (falsch ? 'Getippt' : '') };
    });'''
logM = ('const D = ' + json.dumps(DM, ensure_ascii=False) + ';\n' + LOGIK).replace('__START__', 'morgens').replace('__ZWEI__', 'geloest') \
    .replace('__ZWEI_INIT__', 'this.m.wahl = D.richtig; this.m.liste[0] = Object.assign({ neu: true }, D.pool[0]); this.m.pos = 1;').replace('__EXTRA__', EXTRA)
FM = 'family=Figtree:wght@400;600;700;800&amp;family=Source+Serif+4:opsz,wght@8..60,400;8..60,600'
open('project/Papa.dc.html', 'w', encoding='utf-8', newline='\n').write(seite('Martins Postille', FM, f'a:hover{{color:{OR}}}', martin, logM,
    '{"stand":{"editor":"enum","options":["morgens","geloest"],"default":"morgens"},"$preview":{"width":390,"height":' + HM + '}}', HM))
open('project/Papa-geloest.dc.html', 'w', encoding='utf-8', newline='\n').write(huelle('Martins Postille: Quiz gelöst, Konzert entfernt', 'Papa', 'geloest', HM))
print('gebaut', HB, HM)
