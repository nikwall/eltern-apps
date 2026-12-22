import json, sys, time, urllib.request, urllib.parse, urllib.error
UA = {'User-Agent': 'EntwurfBildsuche/0.1 (private Skizze)'}
ziel = sys.argv[1]; paare = [a.split('=', 1) for a in sys.argv[2:]]
q = {'action': 'query', 'format': 'json', 'prop': 'imageinfo', 'iiprop': 'url|extmetadata', 'iiurlwidth': '960', 'titles': '|'.join('File:' + t for _, t in paare)}
u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q)
for v in range(8):
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30)); break
    except urllib.error.HTTPError as f:
        if f.code != 429: raise
        time.sleep(30)
norm = {n['to']: n['from'] for n in d['query'].get('normalized', [])}
seiten = {norm.get(p['title'], p['title'])[5:]: p for p in d['query']['pages'].values()}
for k, t in paare:
    p = seiten.get(t) or seiten.get(t.replace('_', ' '))
    if not p or 'imageinfo' not in p: print(k, 'FEHLT', t); continue
    ii = p['imageinfo'][0]; m = ii.get('extmetadata', {})
    import re
    g = lambda x: re.sub('<[^>]+>', '', m.get(x, {}).get('value', '')).strip()
    for v in range(6):
        try:
            open(f'{ziel}/{k}.jpg', 'wb').write(urllib.request.urlopen(urllib.request.Request(ii['thumburl'], headers=UA), timeout=60).read()); break
        except urllib.error.HTTPError as f:
            if f.code != 429: raise
            time.sleep(20)
    print(json.dumps({'k': k, 'lizenz': g('LicenseShortName'), 'autor': g('Artist')[:80], 'w': ii.get('thumbwidth'), 'h': ii.get('thumbheight')}, ensure_ascii=False))
    time.sleep(3)
