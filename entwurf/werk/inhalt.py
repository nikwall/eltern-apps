# Inhalte fuer Di 22.12. (heute, in den Apps) und Mi 23. bis Di 29.12. (Plan).
# Wird mit exec() geladen; erwartet B = Bilder-Dict aus werk/bilder.json.
import json

HEUTE = 'Dienstag, 22. Dezember'
TAGE = [['Mi 23.12.', 'Mittwoch, 23. Dezember', ''], ['Do 24.12.', 'Donnerstag, 24. Dezember', 'Heiligabend'],
        ['Fr 25.12.', 'Freitag, 25. Dezember', '1. Feiertag'], ['Sa 26.12.', 'Samstag, 26. Dezember', '2. Feiertag'],
        ['So 27.12.', 'Sonntag, 27. Dezember', ''], ['Mo 28.12.', 'Montag, 28. Dezember', ''],
        ['Di 29.12.', 'Dienstag, 29. Dezember', '']]

I = {}

# ---------- Postkarten mit Spruch (Brigitte) ----------
def karte(k, kurz, alt):
    I[k] = {'titel': kurz, 'kurz': kurz, 'alt': alt, 'bild': B[k], 'quelle': 'Gefunden bei debeste.de'}
karte('p1', 'Die Schokoladenseite', 'Postkarte: Schokoladenstücke, darauf der Spruch „Meine Schokoladenseite habe ich aufgegessen.“')
karte('p2', 'Putzen vor den Feiertagen', 'Postkarte: „An alle, die vor den Feiertagen putzen wie die Wahnsinnigen: Es kommt das Christkind und nicht das Gesundheitsamt.“')
karte('p3', 'Kuchen ist Gemüse', 'Postkarte: ein Stück Schokoladenkuchen, dazu „Mehl ist pflanzlich. Zucker ist pflanzlich. Schokolade ist pflanzlich. Fazit: Kuchen ist Gemüse.“')
karte('p4', 'Die neue Diät', 'Postkarte: „Meine neue Diät: Ich verzichte auf alles, was dick macht. Waage, Spiegel und Fotos.“')
karte('p5', 'Der Plan für Samstag', 'Postkarte: Croissant und Kaffee, dazu ein Plan für Samstag, aus dem ein langes Frühstück und ein Spaziergang werden')
karte('p6', 'Mach den Sekt auf', 'Postkarte: ein gezeichnetes Sektglas, dazu „Komm, mach den Sekt auf, hält doch sonst keiner aus!“')
karte('p7', 'Die zwei großen Probleme', 'Postkarte: „Die 2 großen Probleme der Welt: 1. Kaffee wird von alleine kalt. 2. Bier nicht.“')
karte('p8', 'Ruhe und Gelassenheit', 'Postkarte: „Lieber Gott, gib mir Ruhe und Gelassenheit. Und falls das heute nicht klappt, dann wenigstens genug Kaffee.“')
karte('p9', 'Schockiert', 'Postkarte: „Ich bin schockiert. Oder wie heißt das nochmal, wenn man sich mit Schokolade vollkleckert?“')
karte('p10', 'Kaffee statt beißen', 'Postkarte: „Ich mach jetzt diese neue Diät, wo ich schwarzen Kaffee trinke, anstatt Menschen zu beißen. Läuft ganz ok.“')

# ---------- Forschung (Brigitte) ----------
def fo(k, wer, quelle, titel, text):
    I[k] = {'titel': titel, 'kurz': titel, 'wer': wer, 'quelle': quelle, 'text': text}
fo('f1', 'Neu vom MIT', 'MIT News, 17. Dezember 2026', 'Hauswände aus Seetang', 'Am Media Lab des MIT spinnt ein Roboter feinste Fasern aus Algen. Daraus entstehen ultraleichte Häute für Gebäude.')
fo('f2', 'Neu aus Harvard', 'Harvard Gazette, November 2026', 'Warum das Herbstlaub so bunt wird', 'Eine Forscherin aus Harvard erklärt die Chemie, die manche Blätter gelb und andere orange oder rot färbt.')
fo('f3', 'Neu vom MIT', 'MIT News, 11. Dezember 2026', 'Sternenfeuer im Labor', 'Forscher am MIT nutzen Experimente aus der Fusionsforschung, um die Reaktionen im Inneren von Sternen zu untersuchen.')
fo('f4', 'Neu aus Harvard', 'Harvard Gazette, November 2026', 'Warum so viele Menschen Neandertaler-Erbgut haben', 'Der Genetiker David Reich beantwortet Fragen von Lesern.')
fo('f5', 'Neu vom MIT', 'MIT News, 21. Dezember 2026', 'Das Gehirn merkt, wenn es sich verhört', 'Beim Hören schätzt das Gehirn seine eigene Unsicherheit erstaunlich genau ein.')
fo('f6', 'Neu aus Harvard', 'Harvard Gazette, November 2026', 'Blenden Scheinwerfer heute mehr?', 'Ein Augenarzt glaubt es nicht und erklärt, warum.')
fo('f7', 'Neu aus Harvard', 'Harvard Gazette, September 2026', 'Ein Genlabor am Hafen von Gloucester', 'Was als Hilfe für die Fischer begann, ist heute ein Meereslabor auf Cape Ann.')
fo('f8', 'Neu vom MIT', 'MIT News, 9. Dezember 2026', 'Rechenzentren: Abgase aus dem All sichtbar', 'Satelliten zeigen deutlich mehr Stickoxide rund um ein großes Rechenzentrum in den USA.')
fo('f9', 'Neu aus Harvard', 'Harvard Gazette, November 2026', 'Handyverbot hebt die Schulnoten', 'Eine große Studie aus den USA findet einen kleinen, aber spürbaren Effekt.')

# ---------- Lektion (beide) ----------
# Ein Bild, ein Satz, dazu Kurs oder Projekt. Alles hier ist öffentlich: nur veröffentlichte Projekte,
# Kurswissen in eigenen Worten, keine Folien oder Kursunterlagen.
def le(k, kurz, text, art, herkunft, credit, alt):
    I[k] = {'titel': kurz, 'kurz': kurz, 'text': text, 'art': art, 'herkunft': art + ' ' + herkunft, 'credit': credit, 'alt': alt, 'bild': B[k]}
le('i1', 'Warum es im Winter kalt ist', 'Anfang Januar ist die Erde der Sonne am nächsten, und kalt ist es trotzdem, weil die Nordhalbkugel dann von ihr weggeneigt ist.',
   'Kurs', 'ASTRON 1, Harvard College', 'Grafik: Niklas, aus seiner App Harvard ASTRO1', 'Schaubild: die Erde an vier Punkten ihrer Bahn um die Sonne, die Achse immer gleich geneigt')
le('i2', 'Ein Ausweg für den Gegner', 'Kennedy ließ Chruschtschow in der Kubakrise einen Ausweg ohne Demütigung: Wer Krieg vermeiden will, drängt den Gegner nicht in die Ecke.',
   'Kurs', 'War and Peace, Harvard Business School, nach Robert F. Kennedy, „Thirteen Days“', 'Foto: Stanley Tretick, Wien 1961, gemeinfrei, Wikimedia Commons', 'Kennedy und Chruschtschow geben sich 1961 in Wien die Hand')
le('i3', 'Der Orion ist alt', 'Das Licht der Beteigeuze im Orion war rund 600 Jahre unterwegs: Wer im Winter hinaufschaut, blickt ins Mittelalter.',
   'Kurs', 'ASTRON 1, Harvard College', 'Foto: Rogelio Bernal Andreo, CC BY-SA 3.0, Wikimedia Commons, Ausschnitt. Beteigeuze leuchtet orange, oben links.', 'Das Sternbild Orion mit rötlichen Gaswolken, oben links der orange Stern Beteigeuze')
le('i4', 'Gold braucht Jahrhunderte', 'Gold schützt über Jahrhunderte vor Inflation, über ein paar Jahre aber nicht.',
   'Projekt', 'The Gold Board, nach Erb und Harvey, „The Golden Dilemma“, 2013', 'Ausschnitt aus der App: Goldpreis seit 1960 in heutigen Dollar', 'Kurve des Goldpreises seit 1960 mit Spitzen um 1980, 2011 und 2026')
le('i5', 'Die Abwehr folgt dem Ball', 'Wie hoch eine Abwehr steht, liegt zu zwei Dritteln daran, wo der Ball ist, und nur zu einem Drittel an der Mannschaft.',
   'Projekt', 'Whose line is it?, 20 Spiele der australischen Liga', 'Bild aus dem Projekt: Blau verteidigt, gestrichelt die Höhe der Abwehr, schwarz der Ball', 'Spielfeld von oben mit blauen und orangen Spielern, die Höhe der Abwehr ist gestrichelt')
le('i6', 'KI irrt sich im Chor', 'Wer mehrere KI-Modelle fragt, bekommt kaum eine zweite Meinung: Sie machen mindestens 73 Prozent ihrer Fehler gemeinsam.',
   'Projekt', 'Copies or Colleagues?, Working Paper 2026', 'Grafik aus dem Projekt, übersetzt: Anteil der Fehler, den die anderen auch machen', 'Schaubild: Die Fehler der Menschen laufen auseinander, die der KI-Modelle liegen eng zusammen')
le('i7', 'Fünf Köpfe reichen', 'Für eine gute Prognose reichen wenige Köpfe: Schon der Durchschnitt von fünf holt 86 Prozent dessen heraus, was die ganze Gruppe schafft.',
   'Projekt', 'Whom to Trust, and When?, Entwurf 2026', 'Grafik aus dem Projekt, übersetzt', 'Balken: zwei Menschen schaffen 54 Prozent, drei 71, fünf 86, zehn 95 und 24 schaffen 100 Prozent')
le('i8', 'Alle irren in eine Richtung', 'Prognosen irren sich gemeinsam: Bei der US-Wahl im November lagen alle 27 Fehltipps des Modells auf derselben Seite.',
   'Projekt', '2026 Midterms Forecast, Kurs API-232, Harvard Kennedy School', 'Ausschnitt aus der App: Chancen der Demokraten bei der Wahl zum Senat', 'Karte der US-Bundesstaaten als Kacheln, blau für die Demokraten, rot für die Republikaner')
le('i9', 'Furcht, Ehre, Vorteil', 'Thukydides nannte vor 2.400 Jahren drei Antriebe der Macht, und sie gelten noch heute: Furcht, Ehre und Vorteil.',
   'Kurs', 'War and Peace, Harvard Business School, nach Thukydides, „Der Peloponnesische Krieg“, Buch 1', 'Foto: shakko, CC BY-SA 3.0, Wikimedia Commons, Ausschnitt', 'Büste des Thukydides')
le('i10', 'Eisen aus Sternen', 'Das Eisen im Blut und das Kalzium in den Knochen stammen aus Sternen, die explodiert sind, bevor es die Sonne gab.',
   'Kurs', 'ASTRON 1, Harvard College', 'Foto: NASA, ESA, J. Hester und A. Loll, gemeinfrei. Der Krebsnebel, Rest eines explodierten Sterns.', 'Der Krebsnebel: ein leuchtendes Geflecht aus blauem, grünem und orangem Gas')
le('i11', 'Neugier macht satt', 'In nur einer Oktoberwoche gab es in Harvard 58 Veranstaltungen mit Essen: Wer neugierig ist, wird hier satt.',
   'Projekt', 'Free Food Map', 'Ausschnitt aus der App, Oktober 2026', 'Ausschnitt der App: Vorträge mit Mittagessen, daneben eine Karte von Cambridge')

# ---------- Boston (beide) ----------
BO = json.load(open('werk/boston.json', encoding='utf-8'))
for k, v in BO.items():
    I[k] = {'titel': v[0], 'kurz': v[0], 'viertel': v[1], 'text': v[2], 'bild': B[k], 'credit': v[4]}
NAECHSTES = ['Charlestown', 'Chinatown', 'Cambridge', 'Somerville', 'Cape Cod', 'Cape Ann', 'Beacon Hill', 'North End']

# ---------- Musik (beide) ----------
def lied(k, titel, wer, jahr, sid, warum):
    I[k] = {'titel': titel, 'kurz': titel, 'wer': wer, 'jahr': jahr, 'spotify': sid, 'text': warum}
lied('sb1', 'Massachusetts', 'Bee Gees', '1967', '2R30N7DHSavVqORsbMApqV', 'Ein Lied über das Heimweh nach Massachusetts, dem Staat, in dem Boston liegt. Die Bee Gees waren noch nie dort, als sie es schrieben.')
lied('sb2', 'Dirty Water', 'The Standells', '1966', '3NINDFPIYnyT26cWWRomOQ', 'Bostons heimliche Hymne. Im Fenway Park läuft sie nach jedem Heimsieg der Red Sox.')
lied('sb3', 'Sleigh Ride', 'Boston Pops, Arthur Fiedler', '', '0BL0Xz97IkXED5bhYndUUB', 'Geschrieben hat es Leroy Anderson, ein Harvard-Absolvent. Die Boston Pops spielten es 1948 zum ersten Mal.')
lied('sb4', 'Jingle Bells', 'Ella Fitzgerald', '1960', '3SKKn2RJgtKoxX4t6S35VI', 'Medford bei Boston sagt, das Lied sei dort 1850 entstanden. Ob das stimmt, ist umstritten.')
lied('sb5', 'M.T.A.', 'The Kingston Trio', '1959', '7czDlyNEoVpFzh8A4bNSdS', 'Das Lied von Charlie, der in Bostons U-Bahn festsitzt. Die Fahrkarte dort heißt bis heute CharlieCard.')
lied('sb6', 'Old Cape Cod', 'Patti Page', '1957', '1H625U2yTSLAEZrHFasZ3b', 'Der Ohrwurm über Cape Cod, passend zum Leuchtturm von heute.')
lied('sb7', 'More Than a Feeling', 'Boston', '1976', '1QEEqeFIZktqIpPI4jSVSF', 'Die Band heißt wie die Stadt. Tom Scholz nahm einen Großteil des ersten Albums in seinem Keller auf.')
lied('sb8', 'Please Come to Boston', 'Dave Loggins', '1974', '1pfSKTDigM2xnWG2Y0AquA', 'Eine Einladung nach Boston, für den Frühling.')
lied('sb9', 'Sweet Baby James', 'James Taylor', '1970', '1lZJzhTAzXWgEY3RSw9cvx', 'James Taylor stammt aus Boston. Im Lied fährt er durch den Schnee von Stockbridge nach Boston.')
lied('sb10', 'Sweet Caroline', 'Neil Diamond', '1969', '62AuGbAkt8Ox2IrFFb8GKV', 'Im Fenway Park singen es alle mit, bei jedem Heimspiel der Red Sox.')
lied('sm1', 'Winter', 'The Rolling Stones', '1973', '5BquOJwWEEJMGqXsUNWjHu', 'Aus „Goats Head Soup“. Mick Taylor spielt die Leadgitarre.')
lied('sm2', 'Verdamp lang her', 'BAP', 'live 1984', '6oF2MOllrrHKm3zvojde2k', 'Wolfgang Niedecken singt über seinen Vater. Hier live, von „Live & Deutlich“.')
lied('sm3', 'Run Rudolph Run', 'Keith Richards', '1978', '0wB9KBcgpWsDaHYgrY6gYQ', 'Keiths erste Solo-Single, ein Song von Chuck Berry. Erschienen zu Weihnachten 1978.')
lied('sm4', 'Wild Horses', 'The Rolling Stones', '1971', '52dm9op3rbfAkc1LGXgipW', 'Aus „Sticky Fingers“, eine der schönsten Balladen der Band.')
lied('sm5', 'Do kanns zaubere', 'BAP', '1982', '10eOF4NYTk7mGzXyF7Uxby', 'Die große Liebesballade von BAP, aus „Vun drinne noh drusse“.')
lied('sm6', 'Gimme Shelter', 'The Rolling Stones', '1969', '6H3kDe7CGoWYBabAeVWGiD', 'Merry Clayton singt die zweite Stimme. Sie wurde dafür mitten in der Nacht ins Studio geholt.')
lied('sm7', 'Mit 18', 'Westernhagen', '1978', '0rb4TvajfVkHvxO5ismHvh', 'Aus „Mit Pfefferminz bin ich dein Prinz“. Ein Blick zurück auf die Jugend.')
lied('sm8', 'It’s a Long Way to the Top', 'AC/DC', '1975', '7nemcVsXVFZF01iqpIIo2Y', 'Bon Scott spielt Dudelsack. Heute Abend spielt Dirty Deeds die Songs in Osnabrück.')
lied('sm9', 'You Can’t Always Get What You Want', 'The Rolling Stones', '1969', '6lFZbCc7pn6Lme1NP7qQqQ', 'Am Anfang singt der London Bach Choir.')
lied('sm10', 'Cello', 'Udo Lindenberg', '1973', '0PBOJadCOGsJGUv6zqr8PO', 'Udos Lied über die Schulfreundin, die Cello spielte.')

# ---------- Herrenwitze (Martin) ----------
def wi(k, kurz, text):
    I[k] = {'titel': kurz, 'kurz': kurz, 'text': text}
wi('w1', 'Ich muss ja', 'Ein Mann kommt früher nach Hause und findet seine Frau mit seinem besten Freund im Bett. Er bleibt in der Tür stehen und schüttelt den Kopf: „Heinz, ich muss ja. Aber du?“')
wi('w2', 'Hätten Sie aber können', 'Ein Paar übernachtet in einem teuren Hotel. Am Morgen liegt eine Rechnung über 900 Euro auf dem Tresen. „Für eine Nacht?“ – „Wir haben Sauna, Schwimmbad und Golfplatz. Das stand Ihnen alles zur Verfügung.“ – „Wir haben nichts davon benutzt.“ – „Hätten Sie aber können.“ Der Mann streicht die 900 Euro durch. „Was soll das?“ – „Sie haben mit meiner Frau geschlafen.“ – „Habe ich nicht!“ – „Hätten Sie aber können.“')
wi('w3', 'Drei gute Adressen', 'Ein Mann geht im Dom zur Beichte: „Herr Pfarrer, ich hatte etwas mit einer verheirateten Frau.“ – „War es die Frau Terhorst?“ – „Das sage ich nicht.“ – „Die Frau Brinkmann?“ – „Das sage ich nicht.“ – „Die Frau Schulte?“ – „Das sage ich auch nicht.“ – „Dann gibt es keine Absolution.“ Draußen wartet sein Freund: „Und?“ – „Keine Absolution. Aber drei gute Adressen.“')
wi('w4', 'Was Schmutziges', 'Sie flüstert ihm im Bett ins Ohr: „Sag mir was Schmutziges.“ Er denkt kurz nach: „Küche, Bad, Flur.“')
wi('w5', 'Der Teebeutel', 'Was ist der Unterschied zwischen Schalke und einem Teebeutel? Der Teebeutel bleibt länger im Pokal.')
wi('w6', 'Grund genug', 'Eine Frau beim Scheidungsanwalt. „Haben Sie denn einen Grund?“ – „Ja, zwei Hektar in Wolbeck.“ – „Ich meine: Leben Sie in Gütergemeinschaft?“ – „Nein, in Gievenbeck.“ – „Gute Frau, warum wollen Sie sich überhaupt scheiden lassen?“ – „Mit meinem Mann kann man einfach nicht reden.“')
wi('w7', 'Länger leben', 'Der Arzt nach der Untersuchung: „Ab heute kein Alkohol, keine Zigarren und keine Frauen.“ – „Lebe ich dann länger?“ – „Das nicht. Aber es kommt Ihnen länger vor.“')
wi('w8', 'Der letzte Arzt', 'Keith Richards beim Arzt. „Herr Richards, wenn Sie so weitermachen, sind Sie in fünf Jahren tot.“ Keith zündet sich eine an: „Das hat mein letzter Arzt auch gesagt. Ich war auf seiner Beerdigung.“')
wi('w9', 'Die Hälfte', '„Schatz, was würdest du machen, wenn ich im Lotto gewinne?“ – „Die Hälfte nehmen und abhauen.“ – „Gut. Ich habe zwölf Euro gewonnen. Hier sind sechs. Tschüss.“')
wi('w10', 'Drei Fragen', '„Was kostet bei Ihnen eine Rechtsauskunft?“ – „300 Euro für drei Fragen.“ – „Ist das nicht ziemlich teuer?“ – „Ja. Und Ihre dritte Frage?“')
wi('w11', 'Drei Bier', 'Ein Mann bestellt in seiner Kneipe jeden Abend drei Bier, für sich und seine zwei Brüder in Amerika. Eines Abends bestellt er nur zwei. Der Wirt: „Mein Beileid.“ – „Nein, nein, den beiden geht’s gut. Ich hab nur aufgehört zu trinken.“')

# ---------- Heute in Harvard (beide), aus der Free Food Map, Zeiten in Boston und bei uns ----------
def ha(k, kurz, titel, ort, wann, text, eintritt, quelle):
    I[k] = {'titel': titel, 'kurz': kurz, 'ort': ort, 'wann': wann, 'text': text, 'eintritt': eintritt, 'quelle': quelle}
ha('h1', 'On Location', 'On Location: Drawing the Outdoors', 'Harvard Art Museums, 32 Quincy Street', 'Heute 10 bis 17 Uhr, bei uns 16 bis 23 Uhr',
   'Rund 140 Zeichnungen, Aquarelle und Pastelle, die unter freiem Himmel entstanden sind: von Turner, Constable, Courbet, Manet, Morisot, Cézanne und van Gogh. Noch bis 17. Januar.',
   'Eintritt frei', 'harvardartmuseums.org')
ha('h2', 'Midwinter Revels', 'Midwinter Revels: „American Crossroads“', 'Sanders Theatre, 45 Quincy Street', 'Heute 13 Uhr, bei uns 19 Uhr',
   'Die Winter-Show der Revels mit Liedern, Tänzen und Geschichten. Die Revels gibt es in Cambridge seit 1971.',
   'Karten 47 bis 107 Dollar', 'Harvard Box Office')
ha('h3', 'Heiligabend, Memorial Church', 'Gottesdienst an Heiligabend', 'Memorial Church, Harvard Yard', 'Heute 17 Uhr, bei uns 23 Uhr',
   'Der Heiligabend-Gottesdienst der Universitätskirche, es predigt Matthew Ichihashi Potts. Er wird live auf YouTube und im Radiosender WHRB übertragen.',
   'Eintritt frei', 'memorialchurch.harvard.edu')
ha('h4', 'Gottesdienst zum Nachhören', 'Harvard hat zu: der Gottesdienst von gestern zum Nachhören', 'Memorial Church, Harvard Yard', 'Jederzeit',
   'Am ersten Feiertag sind Universität und Museen geschlossen. Die Aufnahme des Heiligabend-Gottesdienstes steht auf der Seite der Memorial Church.',
   'Frei', 'memorialchurch.harvard.edu')
ha('h5', 'Alfonso Ossorio', 'Alfonso Ossorio: Line and Lineage', 'Harvard Art Museums, 32 Quincy Street', 'Heute 10 bis 17 Uhr, bei uns 16 bis 23 Uhr',
   'Ossorio wurde auf den Philippinen geboren, studierte in Harvard Kunstgeschichte und gehörte nach dem Krieg zur Avantgarde in New York. Zu sehen sind Drucke, Zeichnungen und Bilder in Wachs.',
   'Eintritt frei', 'harvardartmuseums.org')
ha('h6', 'The Way We Never Were', 'The Way We Never Were', 'Harvard Art Museums, 32 Quincy Street', 'Heute 10 bis 17 Uhr, bei uns 16 bis 23 Uhr',
   'Fotografien aus einer Sammlung amerikanischer Berufsfotografen. Sie zeigen, wie solche Bilder prägten, wie Amerika sich nach dem Krieg selbst sah.',
   'Eintritt frei', 'harvardartmuseums.org')
ha('h7', 'Revels, letzte Vorstellung', 'Midwinter Revels: die letzte Vorstellung', 'Sanders Theatre, 45 Quincy Street', 'Heute 13 Uhr, bei uns 19 Uhr',
   'Zum letzten Mal in diesem Winter. Ab morgen gibt es die Show bis 10. Januar auch als Video.',
   'Karten 47 bis 107 Dollar', 'Harvard Box Office')
ha('h8', 'Gold im Naturkundemuseum', 'Au: Origins Unearthed', 'Harvard Museum of Natural History, 26 Oxford Street', 'Heute 9 bis 17 Uhr, bei uns 15 bis 23 Uhr',
   'Nach den Feiertagen öffnet das Naturkundemuseum wieder. Die Ausstellung folgt dem Gold von seiner Entstehung in der Erde bis zu den Stücken von sechs Juwelieren.',
   'Eintritt 20 Dollar', 'hmnh.harvard.edu')
ha('h9', 'Glasblumen', 'Die Glasblumen', 'Harvard Museum of Natural History, 26 Oxford Street', 'Täglich 9 bis 17 Uhr, vom 24. bis 28. Dezember zu',
   '4.300 Modelle aus Glas, die 780 Pflanzenarten zeigen. Leopold und Rudolf Blaschka fertigten sie von 1886 bis 1936 in ihrer Werkstatt bei Dresden.',
   'Eintritt 20 Dollar', 'hmnh.harvard.edu')
ha('h10', 'From Iran', 'From Iran: A Visual Testimony', 'Peabody Museum, 11 Divinity Avenue', 'Täglich 9 bis 17 Uhr, vom 24. bis 28. Dezember zu',
   'Fotografien der iranischen Künstlerin Azadeh Akhlaghi.',
   'Eintritt 20 Dollar', 'peabody.harvard.edu')

# ---------- Quiz (Martin) ----------
def qu(k, jahr, kurz, frage, opts, aufl):
    I[k] = {'titel': kurz, 'kurz': kurz, 'jahr': jahr, 'frage': frage, 'opts': opts, 'richtig': 0, 'aufloesung': aufl}
qu('q1', '1972', 'EM 1972: Wer traf zweimal?', 'EM-Finale in Brüssel gegen die Sowjetunion, 3:0. Wer traf zweimal?', ['Gerd Müller', 'Jupp Heynckes', 'Uli Hoeneß', 'Herbert Wimmer'], 'Gerd Müller traf zweimal, Herbert Wimmer einmal.')
qu('q2', '1970', '1970: Wo kniete Brandt?', 'Willy Brandt kniet vor einem Denkmal nieder. In welcher Stadt?', ['Warschau', 'Prag', 'Moskau', 'Erfurt'], 'Am 7. Dezember 1970 in Warschau, am Denkmal für die Helden des Ghettos.')
qu('q3', '1969', '1969: Wo spielten die Stones gratis?', 'Zwei Tage nach dem Tod von Brian Jones geben die Stones ein Gratiskonzert. Wo?', ['Hyde Park, London', 'Altamont, Kalifornien', 'Wembley-Stadion', 'Waldbühne Berlin'], 'Am 5. Juli 1969 im Londoner Hyde Park.')
qu('q4', '1983', '1983: Welches neue Grundrecht?', 'Mit dem Volkszählungsurteil entwickelt das Bundesverfassungsgericht ein neues Grundrecht. Welches?', ['Informationelle Selbstbestimmung', 'Recht auf Vergessenwerden', 'Vertraulichkeit von IT-Systemen', 'Fernmeldegeheimnis'], 'Das Recht auf informationelle Selbstbestimmung, verkündet am 15. Dezember 1983. Das IT-Grundrecht kam erst 2008.')
qu('q5', '1977', '1977: Gladbachs Gegner in Rom?', 'Borussia Mönchengladbach steht im Finale des Europapokals der Landesmeister in Rom. Gegen wen?', ['FC Liverpool', 'Ajax Amsterdam', 'Real Madrid', 'Juventus Turin'], 'Gegen den FC Liverpool, der 3:1 gewann.')
qu('q6', '1963', '1963: Wie lange blieb Preußen?', 'Preußen Münster spielt in der ersten Bundesliga-Saison. Wie lange blieb der Verein?', ['Eine Saison', 'Drei Spielzeiten', 'Fünf Spielzeiten', 'Bis 1972'], 'Nur eine Saison: 1964 stieg Preußen wieder ab.')
qu('q7', '1976', 'EM 1976: Wer schoss drüber?', 'EM-Finale in Belgrad gegen die Tschechoslowakei, Elfmeterschießen. Wer schoss über das Tor?', ['Uli Hoeneß', 'Rainer Bonhof', 'Dieter Müller', 'Franz Beckenbauer'], 'Uli Hoeneß. Danach lupfte Antonín Panenka den Ball zum Sieg ins Tor.')
qu('q8', '1989', '1989: Wer verlas die Reiseregelung?', 'Am Abend des 9. November verliest ein SED-Funktionär die neue Reiseregelung. Wer?', ['Günter Schabowski', 'Egon Krenz', 'Hans Modrow', 'Erich Honecker'], 'Günter Schabowski, auf einer Pressekonferenz in Ost-Berlin.')
qu('q9', '1966', '1966: Wer entschied auf Tor?', 'Das Wembley-Tor im WM-Finale. Welcher Linienrichter entschied auf Tor?', ['Tofiq Bachramow', 'Gottfried Dienst', 'Kurt Tschenscher', 'Jack Taylor'], 'Tofiq Bachramow. Schiedsrichter Gottfried Dienst hatte ihn gefragt.')
qu('q10', '1971', '1971: Welches Album mit Reißverschluss?', 'Andy Warhol entwirft ein Plattencover mit echtem Reißverschluss. Für welches Album der Stones?', ['Sticky Fingers', 'Exile on Main St.', 'Let It Bleed', 'Some Girls'], '„Sticky Fingers“, 1971.')
import random
random.seed(7)
for k in [k for k in I if k.startswith('q')]:
    o = I[k]['opts'][:]; r = o[0]; random.shuffle(o); I[k]['opts'] = o; I[k]['richtig'] = o.index(r)

# ---------- Termine: Kultur (Brigitte) und Konzerte (Martin) ----------
EV = {
    'e1': ['Weihnachtskonzert „In dulci jubilo“', 'Konzert „In dulci jubilo“', 'Sinfonieorchester Münster, Theater Münster'],
    'e2': ['Picasso und die Keramik', 'Picasso und die Keramik', 'Kunstmuseum Pablo Picasso, bis 21. Februar'],
    'e3': ['Gerhard Richter: „Strich (auf Blau)“ und „Strich (auf Rot)“', 'Richter: zwei Striche', 'LWL-Museum für Kunst und Kultur'],
    'e4': ['Gerhard Richter: „Zwei graue Doppelspiegel für ein Pendel“', 'Richter: Doppelspiegel', 'Dominikanerkirche'],
    'e5': ['Cityadvent: „Neige deines Herzens Ohr!“', 'Cityadvent Überwasser', 'Liebfrauen-Überwasserkirche'],
    'e6': ['„Himmelsleiter“ von Billi Thanner', 'Himmelsleiter Lamberti', 'Am Turm von St. Lamberti'],
    'e7': ['Xmas Lights „Fire & Ice“', 'Xmas Lights im Zoo', 'Allwetterzoo, bis 10. Januar'],
    'e8': ['Stadtmuseum: Münster seit 793', 'Stadtmuseum', 'Stadtmuseum Münster'],
    'e9': ['Friedenssaal im Historischen Rathaus', 'Friedenssaal', 'Historisches Rathaus, Prinzipalmarkt'],
    'e10': ['„Peaceful Colors“ von Gregor Eisenmann', 'Lichtkunst im Bahnhof', 'Empfangshalle des Hauptbahnhofs'],
    'k1': ['Tom Gaebel & His Orchestra: A Swinging Christmas', 'Tom Gaebel: Swinging Christmas', 'Bürgerhaus Ibbenbüren. Weihnachtslieder und Swing mit großem Orchester, Karten ab 59,49 Euro'],
    'k2': ['Ski’s Country Trash', 'Ski’s Country Trash', 'Hyde Park, Osnabrück. Outlaw-Country und dreckiger Rock’n’Roll zwischen Johnny Cash und Elvis, Karten ab 25,30 Euro'],
    'k3': ['Dirty Deeds: A Tribute to AC/DC', 'Dirty Deeds (AC/DC)', 'Lagerhalle, Osnabrück. AC/DC-Tributeband seit 2001, mit den Songs der Bon-Scott-Jahre, Karten ab 23 Euro'],
    'k4': ['Jaya The Cat', 'Jaya The Cat', 'Skaters Palace, Münster. Punk, Reggae und Ska, die Band stammt aus Boston'],
    'k5': ['Weihnachtskonzert „In dulci jubilo“', 'Weihnachtskonzert Theater', 'Sinfonieorchester Münster, Theater Münster'],
    'k6': ['Vivaldi: Die vier Jahreszeiten', 'Vivaldi, Vier Jahreszeiten', 'Philharmonie der Solisten, Friedenskapelle Münster'],
    'k7': ['Orgelkonzert in der Silvesternacht', 'Orgel zu Silvester', 'Apostelkirche Münster'],
}
EVENTS = {k: {'titel': v[0], 'kurz': v[1], 'ort': v[2]} for k, v in EV.items()}

# heute (Di 22) in den Apps
HEUTE_KULTUR = [['e1', 'Heute, 16 und 19 Uhr'], ['e2', 'Di bis So, 10 bis 18 Uhr'], ['e5', 'Täglich geöffnet']]
HEUTE_KULTUR_POOL = [['e3', 'Di bis So, 10 bis 18 Uhr'], ['e10', 'Immer zu sehen'], ['e6', 'Immer zu sehen']]
HEUTE_KONZERTE = [['k1', 'Heute und morgen, 19 Uhr'], ['k2', 'Montag, 28.12., 20 Uhr'], ['k3', 'Dienstag, 29.12., 19.30 Uhr']]
HEUTE_KONZERTE_POOL = [['k4', 'Dienstag, 29.12., 20 Uhr'], ['k5', 'Freitag, 25.12., 16 Uhr']]

KULTUR = [
    [['e1', 'Heute, 14.30 und 17.30 Uhr'], ['e4', 'Mi bis So, 11 bis 18 Uhr'], ['e3', 'Di bis So, 10 bis 18 Uhr']],
    [['e6', 'Immer zu sehen'], ['e1', 'Morgen, 1. Feiertag, 16 Uhr'], ['e2', 'Heute und morgen zu, ab Samstag wieder offen']],
    [['e1', 'Heute, 16 Uhr, letzte Vorstellung'], ['e3', 'Heute zu, ab morgen 10 bis 18 Uhr'], ['e6', 'Immer zu sehen']],
    [['e2', 'Heute, 10 bis 18 Uhr'], ['e3', 'Heute, 10 bis 18 Uhr'], ['e7', 'Täglich, 17 bis 21 Uhr']],
    [['e8', 'Sonntag, 11 bis 18 Uhr'], ['e4', 'Sonntag, 11 bis 18 Uhr'], ['e9', 'Sonntag, 10 bis 16 Uhr']],
    [['e7', 'Täglich, 17 bis 21 Uhr'], ['e10', 'Immer zu sehen'], ['e2', 'Montag zu, ab Dienstag 10 bis 18 Uhr']],
    [['e2', 'Di bis So, 10 bis 18 Uhr'], ['e8', 'Di bis Fr, 10 bis 18 Uhr'], ['e7', 'Täglich, 17 bis 21 Uhr']],
]
KULTUR_POOL = [['e10', 'Immer zu sehen'], ['e9', 'Di bis Fr 10 bis 17, Sa und So 10 bis 16 Uhr'], ['e6', 'Immer zu sehen'], ['e7', 'Täglich, 17 bis 21 Uhr']]
KONZERTE = [
    [['k1', 'Heute, 19 Uhr'], ['k2', 'Mo 28.12., 20 Uhr'], ['k3', 'Di 29.12., 19.30 Uhr']],
    [['k5', 'Morgen, 16 Uhr'], ['k2', 'Mo 28.12., 20 Uhr'], ['k3', 'Di 29.12., 19.30 Uhr']],
    [['k5', 'Heute, 16 Uhr'], ['k2', 'Mo 28.12., 20 Uhr'], ['k3', 'Di 29.12., 19.30 Uhr']],
    [['k2', 'Mo 28.12., 20 Uhr'], ['k3', 'Di 29.12., 19.30 Uhr'], ['k4', 'Di 29.12., 20 Uhr']],
    [['k6', 'Heute, 16 und 20 Uhr'], ['k2', 'Morgen, 20 Uhr'], ['k3', 'Di 29.12., 19.30 Uhr']],
    [['k2', 'Heute, 20 Uhr'], ['k3', 'Morgen, 19.30 Uhr'], ['k4', 'Morgen, 20 Uhr']],
    [['k3', 'Heute, 19.30 Uhr'], ['k4', 'Heute, 20 Uhr'], ['k7', 'Silvester, 22 Uhr']],
]
KONZERTE_POOL = [['k4', 'Di 29.12., 20 Uhr'], ['k6', 'So 27.12., 16 und 20 Uhr'], ['k5', 'Fr 25.12., 16 Uhr']]

PLAN = {
    'boston': ['b2', 'b3', 'b4', 'b5', 'b6', 'b7', 'b8'],
    'harvard': ['h2', 'h3', 'h4', 'h5', 'h6', 'h7', 'h8'],
    'lektion': ['i2', 'i3', 'i4', 'i5', 'i6', 'i7', 'i8'],
    'musikb': ['sb2', 'sb3', 'sb4', 'sb5', 'sb6', 'sb7', 'sb8'],
    'forschung': ['f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8'],
    'meme': ['p2', 'p3', 'p1', 'p5', 'p4', 'p8', 'p7'],
    'kultur': ['mu'] * 7,
    'musikm': ['sm2', 'sm3', 'sm4', 'sm5', 'sm6', 'sm7', 'sm8'],
    'quiz': ['q2', 'q3', 'q4', 'q5', 'q6', 'q7', 'q8'],
    'witz': ['w2', 'w3', 'w4', 'w5', 'w6', 'w7', 'w8'],
    'konzerte': ['mu'] * 7,
}
POOL = {'meme': ['p9', 'p10'], 'forschung': ['f9'], 'musikb': ['sb9', 'sb10'], 'witz': ['w9', 'w10', 'w11'], 'quiz': ['q9', 'q10'],
        'musikm': ['sm9', 'sm10'], 'harvard': ['h9', 'h10'], 'lektion': ['i9', 'i10', 'i11'], 'boston': {f'b{i}': f'b{i}a' for i in range(2, 9)}}
I['mu'] = {'titel': 'Drei Termine', 'kurz': 'Drei Termine'}

BRIG = ('Brigitte', '#a70003', '#ffffff')
MART = ('Martin', '#003a5a', '#ffffff')
BEIDE = ('Beide', '#e4e6e5', '#1f2326')
# Reihenfolge wie in den Apps: erst was beide bekommen, dann Brigitte, dann Martin
REIHEN = [
    ('boston', 'Boston', BEIDE, False, ['Foto schwach', 'Ort langweilig', 'Text zu dünn', 'schon gezeigt']),
    ('harvard', 'Harvard', BEIDE, False, ['nicht bedeutend genug', 'zu speziell', 'an dem Tag zu', 'schon gezeigt']),
    ('lektion', 'Lektion', BEIDE, False, ['zu banal', 'zu kompliziert', 'Bild schwach', 'Satz zu lang', 'nicht für die Eltern']),
    ('musikb', 'Musik', BRIG, False, ['nicht ihr Geschmack', 'zu bekannt', 'passt nicht zum Tag']),
    ('forschung', 'Forschung', BRIG, False, ['langweilig', 'zu speziell', 'zu kompliziert', 'passt nicht zu Brigitte']),
    ('meme', 'Postkarte', BRIG, False, ['nicht witzig', 'zu platt', 'kenne ich schon', 'passt nicht zu Brigitte', 'schlecht zu lesen']),
    ('kultur', 'Kultur', BRIG, True, ['nicht ihr Ding', 'zu weit weg', 'Termin passt nicht', 'schon gezeigt']),
    ('musikm', 'Musik', MART, False, ['nicht sein Geschmack', 'zu bekannt', 'passt nicht zum Tag']),
    ('quiz', 'Quiz', MART, False, ['zu leicht', 'zu schwer', 'nicht seine Zeit', 'Fakt falsch']),
    ('witz', 'Herrenwitz', MART, False, ['nicht witzig', 'zu brav', 'zu derb', 'Pointe zu schwach', 'kenne ich schon']),
    ('konzerte', 'Konzerte', MART, True, ['nicht sein Ding', 'zu weit weg', 'ausverkauft', 'Termin passt nicht']),
]
