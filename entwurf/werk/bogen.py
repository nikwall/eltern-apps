import sys, os
from PIL import Image, ImageDraw
# Kontaktbogen: python -I bogen.py <ordner> <ziel_praefix> [breite] [spalten]
ordner, ziel = sys.argv[1], sys.argv[2]
B = int(sys.argv[3]) if len(sys.argv) > 3 else 330
S = int(sys.argv[4]) if len(sys.argv) > 4 else 4
namen = sorted(os.listdir(ordner))
for blatt in range(0, len(namen), S * 2):
    teil = namen[blatt:blatt + S * 2]
    bilder = []
    for n in teil:
        im = Image.open(os.path.join(ordner, n)).convert('RGB')
        im = im.resize((B, round(im.height * B / im.width)))
        bilder.append((n, im))
    zh = [max(im.height for _, im in bilder[r * S:(r + 1) * S]) + 22 for r in range((len(bilder) + S - 1) // S)]
    bogen = Image.new('RGB', (S * (B + 10), sum(zh)), 'white')
    d = ImageDraw.Draw(bogen)
    for i, (n, im) in enumerate(bilder):
        r, c = divmod(i, S)
        y = sum(zh[:r])
        d.text((c * (B + 10) + 4, y + 4), f'{blatt + i + 1}: {n[:12]}', fill='black')
        bogen.paste(im, (c * (B + 10), y + 20))
    bogen.save(f'{ziel}{blatt // (S * 2) + 1}.jpg', quality=85)
    print(f'{ziel}{blatt // (S * 2) + 1}.jpg', [n[:12] for n in teil])
