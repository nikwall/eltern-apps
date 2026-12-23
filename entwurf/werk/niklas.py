import json, sys
# Baut project/Niklas.dc.html (Plan Mi 23. bis Di 29.12.) und project/Niklas-ersetzt.dc.html.
# Aufruf: python -I werk/niklas.py <Hoehe>   (Inhalte aus werk/inhalt.py)
H = sys.argv[1] if len(sys.argv) > 1 else '1500'
B = json.load(open('werk/bilder.json', encoding='utf-8'))
exec(open('werk/inhalt.py', encoding='utf-8').read())

DATEN = {'tage': TAGE, 'reihen': [{'key': k, 'name': n, 'app': a[0], 'appBg': a[1], 'appFg': a[2], 'fest': f, 'gruende': g} for k, n, a, f, g in REIHEN],
         'items': I, 'plan': PLAN, 'pool': POOL, 'events': EVENTS,
         'termine': {'kultur': KULTUR, 'konzerte': KONZERTE}, 'termPool': {'kultur': KULTUR_POOL, 'konzerte': KONZERTE_POOL}}

GRAU = '#5c666a'
TAG_NEU = '<span style="padding: 1px 7px; border-radius: 9px; background: #135b49; color: #ffffff; font-size: 11px; font-weight: 500">neu</span>'
TAG_VER = '<span style="padding: 0 6px; border: 1px solid #1f2326; border-radius: 9px; color: #1f2326; font-size: 11px; font-weight: 500">verschoben</span>'
KLAMMER = 'display: -webkit-box; -webkit-box-orient: vertical; overflow: hidden'
NOTE = '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" style="flex: none"><path d="M9 18V5l11-2v13" stroke="currentColor" stroke-width="2" fill="none" stroke-linejoin="round"/><circle cx="6" cy="18" r="3" stroke="currentColor" stroke-width="2" fill="none"/><circle cx="17" cy="16" r="3" stroke="currentColor" stroke-width="2" fill="none"/></svg>'

def zelle(r, d):
    z = f'z.{r}.d{d}'
    if r == 'meme':
        inhalt = (f'<img src="{{{{ {z}.bild }}}}" alt="" style="display: block; width: 100%; height: 84px; object-fit: cover; object-position: 50% 35%; border-radius: 6px">'
                  f'<span style="{KLAMMER}; -webkit-line-clamp: 2">{{{{ {z}.titel }}}}</span>')
    elif r == 'boston':
        inhalt = (f'<img src="{{{{ {z}.bild }}}}" alt="" style="display: block; width: 100%; height: 66px; object-fit: cover; border-radius: 6px">'
                  f'<span style="font-weight: 500; {KLAMMER}; -webkit-line-clamp: 2">{{{{ {z}.titel }}}}</span>'
                  f'<span style="color: {GRAU}">{{{{ {z}.viertel }}}}</span>')
    elif r == 'lektion':
        inhalt = (f'<img src="{{{{ {z}.bild }}}}" alt="" style="display: block; width: 100%; height: 66px; object-fit: cover; border-radius: 6px">'
                  f'<span style="font-weight: 500; {KLAMMER}; -webkit-line-clamp: 2">{{{{ {z}.titel }}}}</span>'
                  f'<span style="color: {GRAU}">{{{{ {z}.art }}}}</span>')
    elif r == 'forschung':
        inhalt = f'<span style="{KLAMMER}; -webkit-line-clamp: 3">{{{{ {z}.titel }}}}</span>'
    elif r in ('kultur', 'konzerte'):
        inhalt = ''.join(f'<span style="display: block; {KLAMMER}; -webkit-line-clamp: 2">{{{{ {z}.e{j} }}}}</span>' for j in range(3))
    elif r in ('musikb', 'musikm'):
        inhalt = (f'<span style="display: flex; gap: 5px; align-items: flex-start; font-weight: 500">{NOTE}<span style="{KLAMMER}; -webkit-line-clamp: 2">{{{{ {z}.titel }}}}</span></span>'
                  f'<span style="color: {GRAU}; {KLAMMER}; -webkit-line-clamp: 1">{{{{ {z}.wer }}}}</span>')
    else:
        inhalt = f'<span style="{KLAMMER}; -webkit-line-clamp: 3">{{{{ {z}.titel }}}}</span>'
    marken = (f'<span style="display: flex; flex-wrap: wrap; gap: 4px; margin-top: auto">'
              f'<sc-if value="{{{{ {z}.neu }}}}" hint-placeholder-val="{{{{ false }}}}">{TAG_NEU}</sc-if>'
              f'<sc-if value="{{{{ {z}.versch }}}}" hint-placeholder-val="{{{{ false }}}}">{TAG_VER}</sc-if>'
              f'<sc-if value="{{{{ {z}.wartet }}}}" hint-placeholder-val="{{{{ false }}}}"><span style="color: {GRAU}; font-size: 12px; font-style: italic">Claude sucht Ersatz …</span></sc-if>'
              f'</span>')
    return (f'<button onClick="{{{{ {z}.pick }}}}" aria-pressed="{{{{ {z}.an }}}}" style="display: flex; flex-direction: column; gap: 5px; min-width: 0; min-height: 56px; box-sizing: border-box; padding: 7px 8px; border: 1px solid #d3d7d5; border-radius: 10px; background: #ffffff; outline: 2px solid {{{{ {z}.ring }}}}; outline-offset: -1px; color: #1f2326; text-align: left; font: inherit; font-size: 13px; line-height: 1.3; cursor: pointer">'
            f'{inhalt}{marken}</button>')

SPALTEN = 'display: grid; grid-template-columns: 112px repeat(7, minmax(0, 1fr)); gap: 6px'
kopf = ''.join(f'<div style="padding: 0 2px 4px"><p style="margin: 0; font-weight: 500">{t[0]}</p><p style="margin: 0; min-height: 17px; color: {GRAU}; font-size: 12px">{t[2]}</p></div>' for t in TAGE)
reihen = ''
vorher = None
for k, n, a, f, g in REIHEN:
    if vorher and vorher != a[0]:
        reihen += '<div style="height: 8px; border-bottom: 1px solid #d3d7d5; margin-bottom: 8px"></div>'
    vorher = a[0]
    reihen += (f'<div style="{SPALTEN}">'
               f'<div style="display: flex; flex-direction: column; align-items: flex-start; gap: 5px; padding-top: 6px">'
               f'<span style="padding: 2px 8px; border-radius: 10px; background: {a[1]}; color: {a[2]}; font-size: 12px; font-weight: 500">{a[0]}</span>'
               f'<span style="font-weight: 500">{n}</span>'
               + (f'<span style="color: {GRAU}; font-size: 12px">am Datum fest</span>' if f else '') +
               '</div>' + ''.join(zelle(k, d) for d in range(7)) + '</div>')

tagknopf = ''.join(f'<button onClick="{{{{ t.d{k}.klick }}}}" aria-pressed="{{{{ t.d{k}.an }}}}" aria-label="{TAGE[k][1]}" style="min-height: 44px; padding: 2px 0; border: 1px solid #a9b0ad; border-radius: 8px; background: {{{{ t.d{k}.bg }}}}; color: {{{{ t.d{k}.fg }}}}; font: inherit; font-size: 12px; line-height: 1.2; cursor: pointer">{TAGE[k][0][:2]}<br>{TAGE[k][0][3:6]}</button>' for k in range(7))

KNOPF = 'min-height: 44px; padding: 0 16px; border: 1.5px solid #1f2326; border-radius: 10px; background: #ffffff; color: #1f2326; font: inherit; font-weight: 500; cursor: pointer'
KNOPF_VOLL = 'min-height: 44px; padding: 0 16px; border: 1.5px solid #1f2326; border-radius: 10px; background: #1f2326; color: #ffffff; font: inherit; font-weight: 500; cursor: pointer'
KNOPF_AUS = 'min-height: 44px; padding: 0 16px; border: 1.5px solid #c9cecc; border-radius: 10px; background: #f4f4f2; color: #5c666a; font: inherit; font-weight: 500; cursor: not-allowed'
optionen = ''.join(f'<li style="display: flex; justify-content: space-between; gap: 8px; padding: 8px 10px; border-radius: 8px; background: {{{{ d.o{i}.bg }}}}"><span>{{{{ d.o{i}.text }}}}</span><span style="color: #135b49; font-weight: 500">{{{{ d.o{i}.mark }}}}</span></li>' for i in range(4))
termine = ''.join(f'''<div style="display: flex; flex-direction: column; gap: 4px; padding-bottom: 12px; border-bottom: 1px solid #e4e6e5">
<p style="margin: 0; font-size: 14px">{{{{ d.e{j}.wann }}}}</p>
<p style="margin: 0; font-weight: 500">{{{{ d.e{j}.titel }}}}</p>
<p style="margin: 0; color: {GRAU}; font-size: 14px">{{{{ d.e{j}.ort }}}}</p>
<sc-if value="{{{{ d.e{j}.neu }}}}" hint-placeholder-val="{{{{ false }}}}"><p style="margin: 0; font-size: 13px">{TAG_NEU} Abgelehnt war: {{{{ d.e{j}.alt }}}}, weil: {{{{ d.e{j}.weil }}}}</p></sc-if>
<sc-if value="{{{{ d.e{j}.kann }}}}" hint-placeholder-val="{{{{ true }}}}"><button onClick="{{{{ d.e{j}.weg }}}}" aria-label="{{{{ d.e{j}.label }}}}" style="align-self: flex-start; min-height: 44px; padding: 0 14px; border: 1.5px solid #1f2326; border-radius: 10px; background: #ffffff; color: #1f2326; font: inherit; font-size: 14px; font-weight: 500; cursor: pointer">Ablehnen</button></sc-if>
<sc-if value="{{{{ d.e{j}.wartet }}}}" hint-placeholder-val="{{{{ false }}}}"><p role="status" style="margin: 0; color: {GRAU}; font-style: italic">Claude sucht Ersatz …</p></sc-if>
<sc-if value="{{{{ d.e{j}.ohne }}}}" hint-placeholder-val="{{{{ false }}}}"><p style="margin: 0; color: {GRAU}; font-size: 13px">Im Entwurf liegt dafür kein weiterer Ersatz bereit.</p></sc-if>
</div>''' for j in range(3))

grund = f'''<sc-if value="{{{{ g.zeigen }}}}" hint-placeholder-val="{{{{ false }}}}">
<div style="display: flex; flex-direction: column; gap: 10px; padding: 14px; border: 1.5px solid #1f2326; border-radius: 12px; background: #fafaf9">
<p style="margin: 0; font-weight: 500">Warum lehnst du „{{{{ g.was }}}}“ ab?</p>
<p style="margin: 0; color: {GRAU}; font-size: 13px">Dein Grund geht in die nächsten Vorschläge ein. Mehrere sind möglich.</p>
<div role="group" aria-label="Gründe" style="display: flex; flex-wrap: wrap; gap: 6px">
<sc-for list="{{{{ g.chips }}}}" as="c" hint-placeholder-count="4"><button onClick="{{{{ c.klick }}}}" aria-pressed="{{{{ c.an }}}}" style="min-height: 44px; padding: 0 12px; border: 1.5px solid #1f2326; border-radius: 22px; background: {{{{ c.bg }}}}; color: {{{{ c.fg }}}}; font: inherit; font-size: 14px; cursor: pointer">{{{{ c.text }}}}</button></sc-for>
</div>
<label for="eigener-grund" style="font-size: 14px; font-weight: 500">Eigener Grund, wenn du magst</label>
<input id="eigener-grund" type="text" value="{{{{ g.text }}}}" onChange="{{{{ g.tippe }}}}" placeholder="zum Beispiel: Pointe zu früh verraten" style="min-height: 44px; box-sizing: border-box; padding: 0 12px; border: 1.5px solid #7a8487; border-radius: 10px; background: #ffffff; color: #1f2326; font: inherit">
<div style="display: flex; flex-wrap: wrap; gap: 8px">
<sc-if value="{{{{ g.bereit }}}}" hint-placeholder-val="{{{{ false }}}}"><button onClick="{{{{ g.ok }}}}" style="{KNOPF_VOLL}">Ablehnen, Claude macht einen neuen</button></sc-if>
<sc-if value="{{{{ g.nichtBereit }}}}" hint-placeholder-val="{{{{ true }}}}"><button disabled style="{KNOPF_AUS}">Erst einen Grund wählen</button></sc-if>
<button onClick="{{{{ g.nein }}}}" style="{KNOPF}">Abbrechen</button>
</div>
</div>
</sc-if>'''

detail = f'''<section aria-label="Ausgewählter Beitrag" style="flex: 1 1 330px; min-width: 0; max-width: 420px; box-sizing: border-box; padding: 20px; display: flex; flex-direction: column; gap: 14px; background: #ffffff; border: 1px solid #d3d7d5; border-radius: 14px">
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px">
<span style="padding: 2px 8px; border-radius: 10px; background: {{{{ d.appBg }}}}; color: {{{{ d.appFg }}}}; font-size: 12px; font-weight: 500">{{{{ d.app }}}}</span>
<span style="font-size: 14px; font-weight: 500">{{{{ d.rubrik }}}}</span>
<span style="color: {GRAU}; font-size: 14px">{{{{ d.tag }}}}</span>
</div>
<sc-if value="{{{{ d.isMeme }}}}" hint-placeholder-val="{{{{ false }}}}">
<img src="{{{{ d.bild }}}}" alt="{{{{ d.alt }}}}" style="display: block; width: 100%; height: 300px; object-fit: contain; background: #f4f4f2; border-radius: 8px">
<p style="margin: 0; color: {GRAU}; font-size: 13px">{{{{ d.quelle }}}}</p>
</sc-if>
<sc-if value="{{{{ d.isHarvard }}}}" hint-placeholder-val="{{{{ true }}}}">
<p style="margin: 0; color: {GRAU}; font-size: 13px">Quelle: {{{{ d.quelle }}}}, gefunden über die Free Food Map</p>
<h2 style="margin: 0; font-size: 20px; line-height: 1.25">{{{{ d.titel }}}}</h2>
<p style="margin: 0; font-weight: 500">{{{{ d.wann }}}}</p>
<p style="margin: 0; color: {GRAU}">{{{{ d.ort }}}} · {{{{ d.eintritt }}}}</p>
<p style="margin: 0">{{{{ d.text }}}}</p>
</sc-if>
<sc-if value="{{{{ d.isBoston }}}}" hint-placeholder-val="{{{{ false }}}}">
<img src="{{{{ d.bild }}}}" alt="{{{{ d.titel }}}}" style="display: block; width: 100%; height: auto; border-radius: 8px">
<p style="margin: 0; color: {GRAU}; font-size: 13px">{{{{ d.credit }}}}</p>
<h2 style="margin: 0; font-size: 20px; line-height: 1.25">{{{{ d.titel }}}}</h2>
<p style="margin: 0; color: {GRAU}">{{{{ d.viertel }}}}</p>
<p style="margin: 0">{{{{ d.text }}}}</p>
</sc-if>
<sc-if value="{{{{ d.isLektion }}}}" hint-placeholder-val="{{{{ false }}}}">
<img src="{{{{ d.bild }}}}" alt="{{{{ d.alt }}}}" style="display: block; width: 100%; height: auto; border-radius: 8px">
<p style="margin: 0; color: {GRAU}; font-size: 13px">{{{{ d.credit }}}}</p>
<h2 style="margin: 0; font-size: 19px; line-height: 1.35">{{{{ d.text }}}}</h2>
<p style="margin: 0; font-weight: 500">{{{{ d.herkunft }}}}</p>
</sc-if>
<sc-if value="{{{{ d.isForschung }}}}" hint-placeholder-val="{{{{ false }}}}">
<p style="margin: 0; color: {GRAU}; font-size: 13px">{{{{ d.quelle }}}}</p>
<h2 style="margin: 0; font-size: 20px; line-height: 1.25">{{{{ d.titel }}}}</h2>
<p style="margin: 0">{{{{ d.text }}}}</p>
</sc-if>
<sc-if value="{{{{ d.isTermine }}}}" hint-placeholder-val="{{{{ false }}}}">
<p style="margin: 0; color: {GRAU}; font-size: 13px">{{{{ d.termineInfo }}}} In der App können sie jeden Tipp entfernen, dann rückt ein neuer nach.</p>
{termine}
</sc-if>
<sc-if value="{{{{ d.isWitz }}}}" hint-placeholder-val="{{{{ false }}}}">
<h2 style="margin: 0; font-size: 20px; line-height: 1.25">{{{{ d.titel }}}}</h2>
<p style="margin: 0; font-size: 17px; line-height: 1.5">{{{{ d.text }}}}</p>
</sc-if>
<sc-if value="{{{{ d.isQuiz }}}}" hint-placeholder-val="{{{{ false }}}}">
<p style="margin: 0; color: {GRAU}; font-size: 13px">Die Quizfrage · {{{{ d.jahr }}}}</p>
<h2 style="margin: 0; font-size: 20px; line-height: 1.25">{{{{ d.frage }}}}</h2>
<ol style="margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 4px">{optionen}</ol>
<p style="margin: 0">{{{{ d.aufloesung }}}}</p>
</sc-if>
<sc-if value="{{{{ d.isMusik }}}}" hint-placeholder-val="{{{{ false }}}}">
<h2 style="margin: 0; font-size: 20px; line-height: 1.25">{{{{ d.titel }}}}</h2>
<p style="margin: 0; color: {GRAU}">{{{{ d.wer }}}} · {{{{ d.jahr }}}}</p>
<p style="margin: 0">{{{{ d.text }}}}</p>
<p style="margin: 0; color: {GRAU}; font-size: 13px">Spielt in der App als Ausschnitt von 30 Sekunden, über {{{{ d.spotify }}}}</p>
</sc-if>
<sc-if value="{{{{ d.aktionen }}}}" hint-placeholder-val="{{{{ true }}}}">
<div style="display: flex; flex-direction: column; gap: 10px; padding-top: 14px; border-top: 1px solid #d3d7d5">
<sc-if value="{{{{ d.istNeu }}}}" hint-placeholder-val="{{{{ false }}}}"><p style="margin: 0; font-size: 14px">{TAG_NEU} Neu von Claude. Abgelehnt war: {{{{ d.alt2 }}}}, weil: {{{{ d.weil2 }}}}</p></sc-if>
<sc-if value="{{{{ d.beweglich }}}}" hint-placeholder-val="{{{{ true }}}}">
<p style="margin: 0; font-size: 14px; font-weight: 500">Verschieben auf</p>
<div role="group" aria-label="Verschieben auf" style="display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 4px">{tagknopf}</div>
<p style="margin: 0; color: {GRAU}; font-size: 13px">Der Beitrag an dem Tag rückt dafür auf diesen Platz.</p>
</sc-if>
<sc-if value="{{{{ d.kannAblehnen }}}}" hint-placeholder-val="{{{{ true }}}}"><button onClick="{{{{ d.ablehnen }}}}" style="{KNOPF}">Ablehnen …</button></sc-if>
<sc-if value="{{{{ d.wartet }}}}" hint-placeholder-val="{{{{ false }}}}"><p role="status" style="margin: 0; color: {GRAU}; font-style: italic">Claude sucht Ersatz …</p></sc-if>
<sc-if value="{{{{ d.keinErsatz }}}}" hint-placeholder-val="{{{{ false }}}}"><p style="margin: 0; color: {GRAU}; font-size: 13px">Im Entwurf liegt dafür kein weiterer Ersatz bereit.</p></sc-if>
</div>
</sc-if>
{grund}
</section>'''

gruende = f'''<section aria-label="Deine Gründe" style="display: flex; flex-wrap: wrap; gap: 16px 40px; padding: 18px 20px; background: #ffffff; border: 1px solid #d3d7d5; border-radius: 14px">
<div style="flex: 1 1 520px; min-width: 0; display: flex; flex-direction: column; gap: 8px">
<h2 style="margin: 0; font-size: 17px; line-height: 1.3">Deine Gründe</h2>
<p style="margin: 0; color: {GRAU}; font-size: 14px">Jede Ablehnung mit Grund landet hier. Claude richtet die nächsten Vorschläge danach.</p>
<sc-if value="{{{{ keineGruende }}}}" hint-placeholder-val="{{{{ true }}}}"><p style="margin: 0; font-size: 14px">Noch keine Ablehnung in dieser Woche.</p></sc-if>
<sc-if value="{{{{ hatGruende }}}}" hint-placeholder-val="{{{{ false }}}}">
<ul style="margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 6px">
<sc-for list="{{{{ gruende }}}}" as="x" hint-placeholder-count="1"><li style="display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 8px; font-size: 14px"><span style="padding: 1px 7px; border-radius: 9px; background: {{{{ x.appBg }}}}; color: {{{{ x.appFg }}}}; font-size: 11px; font-weight: 500">{{{{ x.app }}}}</span><span style="font-weight: 500">{{{{ x.rubrik }}}}: {{{{ x.titel }}}}</span><span style="color: {GRAU}">weil: {{{{ x.weil }}}}</span></li></sc-for>
</ul>
</sc-if>
</div>
<div style="flex: 1 1 360px; min-width: 0; display: flex; flex-direction: column; gap: 8px">
<h2 style="margin: 0; font-size: 17px; line-height: 1.3">Aus den Apps entfernt, heute</h2>
<p style="margin: 0; color: {GRAU}; font-size: 14px">Was Brigitte und Martin selbst wegtippen, zählt auch.</p>
<p style="margin: 0; font-size: 14px"><span style="padding: 1px 7px; border-radius: 9px; background: #003a5a; color: #ffffff; font-size: 11px; font-weight: 500">Martin</span> <span style="font-weight: 500">Konzerte: Tom Gaebel, A Swinging Christmas</span></p>
<p style="margin: 0; font-size: 14px"><span style="padding: 1px 7px; border-radius: 9px; background: #a70003; color: #ffffff; font-size: 11px; font-weight: 500">Brigitte</span> <span style="font-weight: 500">Kultur: Cityadvent in Überwasser</span></p>
</div>
</section>'''

JS = open('werk/niklas_logik.js', encoding='utf-8').read().replace('__DATEN__', json.dumps(DATEN, ensure_ascii=False))
assert '</script' not in JS

seite = f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>Niklas: Plan für sieben Tage</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&amp;display=swap">
<style>
body{{margin:0}}
</style>
</helmet>
<div style="box-sizing: border-box; width: 100%; min-height: {H}px; padding: 32px 32px 40px; background: #f4f4f2; color: #1f2326; font-family: Roboto, sans-serif; font-size: 15px; line-height: 1.45">
<div style="max-width: 1440px; margin: 0 auto; display: flex; flex-direction: column; gap: 22px">
<header style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 12px 32px">
<div style="display: flex; flex-direction: column; gap: 4px">
<h1 style="margin: 0; font-size: 30px; line-height: 1.2; font-weight: 700">Plan für die nächsten sieben Tage</h1>
<p style="margin: 0; color: {GRAU}">Mittwoch, 23. bis Dienstag, 29. Dezember. Tippe einen Beitrag an, um ihn zu sehen, zu verschieben oder abzulehnen.</p>
</div>
<p style="margin: 0; color: {GRAU}; font-size: 14px">Heute, Dienstag, läuft schon in den Apps. Jeder neue Tag beginnt um 6 Uhr.</p>
</header>
<div style="display: flex; flex-wrap: wrap; align-items: flex-start; gap: 24px">
<div style="flex: 999 1 860px; min-width: 0; display: flex; flex-direction: column; gap: 22px">
<div style="overflow-x: auto">
<div style="min-width: 900px; display: flex; flex-direction: column; gap: 6px">
<div style="{SPALTEN}"><div></div>{kopf}</div>
{reihen}
</div>
</div>
{gruende}
</div>
{detail}
</div>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"stand":{{"editor":"enum","options":["plan","ersetzt"],"default":"plan"}},"$preview":{{"width":1440,"height":{H}}}}}'>
{JS}
</script>
</body>
</html>
'''
assert "'" not in JS.split('const D = ')[0]
open('project/Niklas.dc.html', 'w', encoding='utf-8', newline='\n').write(seite)

zwei = f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>Niklas: Witz abgelehnt, Quiz verschoben</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
body{{margin:0}}
</style>
</helmet>
<div style="width: 100%"><dc-import name="Niklas" stand="ersetzt" hint-size="100%,{H}px"></dc-import></div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1440,"height":{H}}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
open('project/Niklas-ersetzt.dc.html', 'w', encoding='utf-8', newline='\n').write(zwei)
print('gebaut', H, len(seite))
