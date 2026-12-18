"""Baut die Website aus programm.txt und vorwort.txt.

Aufruf:  python bauen.py
Benötigt nur Python 3.9+, keine Zusatzpakete.

Schreibweise in programm.txt
  # Titel            neue Seite (Ort oder Thema)
  ## Titel           Veranstaltung
  ### Titel          Zwischenüberschrift
  - Text             Listenpunkt
  | Feld: A // B     Angabe, // = neue Zeile
  @termin 2027-03-30 14:30-16:00      (mehrere Uhrzeiten mit Komma)
  @zeitraum 2027-01-14 2027-03-29 10:00-16:00 | Text für den Kalender
  @kosten frei  oder  @kosten 10 Euro
  @anmeldung ja|nein
  @familie           für Kinder und Familien
  @zugang voll hilfe wc wchilfe park blind lift
  @bild datei.webp | Bildbeschreibung
"""
import calendar
import datetime as dt
import html
import re
import struct
from pathlib import Path

import karte

HIER = Path(__file__).resolve().parent
ZIEL = HIER.parent
PDF = 'sk_522_26_veranstaltungsprogramm_2027_amt_67_barrierefrei.pdf'
JAHR = 2027
MON = 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember'.split()
TAG = 'Montag Dienstag Mittwoch Donnerstag Freitag Samstag Sonntag'.split()

# Titelanfang in programm.txt: (Dateiname, Kurzname)
SEITEN = {
    'Finkens Garten': ('finkens-garten', 'Finkens Garten'),
    'Flora und Botanischer Garten': ('botanischer-garten', 'Flora und Botanischer Garten'),
    'Grüne Schule Flora': ('gruene-schule-flora', 'Grüne Schule Flora'),
    'Forstbotanischer Garten': ('forstbotanischer-garten', 'Forstbotanischer Garten'),
    'Fortis Colonia': ('koelner-festungstage', 'Kölner Festungstage'),
    'FREILUGA': ('freiluga', 'Freiluga'),
    'Friedhöfe': ('friedhoefe', 'Friedhöfe'),
    'Wildtierauffangstation': ('wildtierauffangstation', 'Wildtierauffangstation Gut Leidenhausen'),
    'Greifvogelstation': ('greifvogelstation', 'Greifvogelstation Köln'),
    'Internationaler Tag des Waldes': ('tag-des-waldes', 'Internationaler Tag des Waldes'),
    'Internationaler Tag des Baumes': ('tag-des-baumes', 'Tag des Baumes und Kölner Stadtnatur'),
    'Krematorium': ('krematorium', 'Krematorium auf dem Westfriedhof'),
    'Lindenthaler Tierpark': ('lindenthaler-tierpark', 'Lindenthaler Tierpark'),
    'Rheinpark': ('rheinpark', 'Rheinpark'),
    'Stadtgärtnerei': ('stadtgaertnerei', 'Stadtgärtnerei Köln'),
    'Umweltbildungszentrum': ('gut-leidenhausen', 'Gut Leidenhausen'),
    'Waldmuseum': ('haus-des-waldes', 'Waldmuseum „Haus des Waldes“'),
    'Waldschule': ('waldschule', 'Waldschule Köln'),
    'Ein Wald': ('ein-wald-fuer-koeln', 'Ein Wald für Köln'),
    'Schutzgemeinschaft': ('schutzgemeinschaft-deutscher-wald', 'Schutzgemeinschaft Deutscher Wald Köln'),
    'Wildpark': ('wildpark-duennwald', 'Wildpark Dünnwald'),
}
# Kürzel: (Kurztext, Überschrift, Erläuterung)
SYMBOL = {
    'voll': ('Für Rollstuhlfahrer*innen voll zugänglich', 'Die Veranstaltung ist für Rollstuhlfahrer*innen voll zugänglich', 'Ebenerdiger Zugang oder mit einer Stufe von maximal drei Zentimetern. Alternativ gibt es eine Rampe mit höchstens sechs Prozent Steigung. Die Eingangstür ist mindestens 90 Zentimeter breit.'),
    'hilfe': ('Für Rollstuhlfahrer*innen eingeschränkt zugänglich', 'Die Veranstaltung ist für Rollstuhlfahrer*innen eingeschränkt zugänglich', 'Zugang nur mit Hilfe möglich. Die Eingangstür hat eine Breite von mindestens 90 Zentimetern.'),
    'park': ('Markierte Behindertenparkplätze vorhanden', 'Markierte Behindertenparkplätze sind vorhanden', ''),
    'wc': ('Toiletten für Rollstuhlfahrer*innen voll zugänglich', 'Die Toiletten sind für Rollstuhlfahrer*innen voll zugänglich', 'WC stufenlos erreichbar, die Tür ist breiter als 90 Zentimeter. Seitlich der Toilette gibt es beidseitig mindestens 95 Zentimeter Platz, vor dem WC mehr als 150 mal 150 Zentimeter.'),
    'wchilfe': ('Toiletten für Rollstuhlfahrer*innen eingeschränkt zugänglich', 'Die Toiletten sind für Rollstuhlfahrer*innen eingeschränkt zugänglich', 'Tür mehr als 70 Zentimeter breit. Seitlich des WCs gibt es mehr als 70 Zentimeter Platz, möglicherweise nur auf einer Seite der Toilette. Der Raum vor dem WC ist größer als 100 Zentimeter.'),
    'blind': ('Hilfen für Blinde und Sehbehinderte', 'Hilfen für Blinde und Sehbehinderte', 'Große Schrift, taktile Hinweise oder andere Hilfen vorhanden.'),
    'lift': ('Aufzüge für Rollstuhlfahrer*innen voll zugänglich', 'Die Aufzüge sind für Rollstuhlfahrer*innen voll zugänglich', 'Die Türen des Lifts sind breiter als 90 Zentimeter. Die Kabine misst in der Tiefe mehr als 140 Zentimeter und in der Breite mehr als 110 Zentimeter. In einer Höhe zwischen 70 und 110 Zentimetern sind außen und innen Elemente zur Bedienung angebracht.'),
}
# Wiederkehrende Angebote: Datumsfeld, Vorlesetext, Titel, Zeit, Seite, Anker, Merkmale
REGELM = [
    ('1. Mi', 'Jeden 1. Mittwoch im Monat', 'Führung durch den Forstbotanischen Garten', '14:30 Uhr', 'forstbotanischer-garten', '', dict(kosten='frei', anmeldung='nein', zugang=['hilfe'])),
    ('3. Sa', 'Jeden 3. Samstag im Monat', 'Führung durch den Forstbotanischen Garten', '15 Uhr', 'forstbotanischer-garten', '', dict(kosten='frei', anmeldung='ja', zugang=['hilfe'])),
    ('1. Mi', 'Jeden 1. Mittwoch im Monat', 'Natur entdecken – Spaziergang durch die Wahner Heide', '14 bis 16:30 Uhr', 'schutzgemeinschaft-deutscher-wald', 'natur-entdecken-spaziergang-durch-die-wahner-heide', dict(kosten='frei', anmeldung='nein')),
    ('2. Mi', 'Jeden 2. Mittwoch im Monat', 'Führung im Wildpark Dünnwald', '14 bis 15:30 Uhr', 'wildpark-duennwald', '', dict(kosten='frei', anmeldung='nein')),
    ('2. und 4. So', 'Jeden 2. und 4. Sonntag im Monat', 'Bienenhaus in Finkens Garten geöffnet', 'März bis November und am 1. Advent, 11 bis 16 Uhr', 'finkens-garten', '', {}),
]
E = html.escape


def standard(v):
    """Hinweise „wenn nicht anders angegeben“ direkt bei der Veranstaltung ergänzen."""
    vorhanden = [a for a, _ in v['felder']]
    e = []
    if v['seite'] == 'botanischer-garten' and v['kosten'].startswith('7'):
        e = [('Treffpunkt:', ['Haupteingang (gegenüber Zoo)']),
             ('Kosten:', ['7 Euro für Erwachsene, 4 Euro für Schüler*innen, Studierende, Kinder, Schwerbehinderte, Köln-Pass Inhaber*Innen und NRW-Ehrenamtler*Innen']),
             ('Anmeldung:', ['Erforderlich bis 7 Tage vorher unter anmeldung-botanischergarten@stadt-koeln.de. Die Anzahl der Teilnehmenden ist beschränkt.'])]
    elif v['seite'] == 'finkens-garten':
        e = [('Treffpunkt:', ['Eingangstor Finkens Garten'])] + ([('Kosten:', ['Kostenlos'])] if v['kosten'] else [])
    elif v['seite'] == 'gut-leidenhausen':
        e = [('Treffpunkt:', ['Umweltbildungszentrum Gut Leidenhausen', 'Gut Leidenhausen 1, 51147 Köln-Porz']),
             ('Kosten:', ['Kostenlos, eine Anmeldung ist nicht erforderlich'])]
    elif v['seite'] == 'koelner-festungstage':
        e = [('Kosten:', ['Kostenlos'])]
    return [x for x in e if x[0] not in vorhanden]


def slug(t):
    t = t.lower().translate(str.maketrans({'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'ß': 'ss'}))
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')[:70].strip('-')


MUSTER = re.compile(r'(?P<mail>[\w.+-]+@[\w-]+(?:\.[\w-]+)+)|(?P<web>www\.[\wäöü-]+(?:\.[\w-]+)+(?:/[\w/-]*)?)'
                    r'|(?P<tel>(?<![\d.])0\d{3,4} \d[\d -]{4,}\d)')


def text(t):
    """Mailadressen, Internetadressen und Telefonnummern verlinken."""
    aus, pos = '', 0
    for m in MUSTER.finditer(t):
        aus += E(t[pos:m.start()])
        w, pos = m[0], m.end()
        if m['mail']:
            aus += f'<a href="mailto:{w}">{w}</a>'
        elif m['web']:
            aus += f'<a href="{"https" if "stadt-koeln" in w else "http"}://{E(w)}">{E(w)}</a>'
        elif t[:m.start()].endswith('F: '):
            aus += w
        else:
            aus += f'<a href="tel:+49{re.sub("[^0-9]", "", w)[1:]}">{w}</a>'
    return (aus + E(t[pos:])).replace('e. V.', 'e.&nbsp;V.')


# ---------- Einlesen ----------
def neu(t):
    sl, kurz = next(x for k, x in SEITEN.items() if t.startswith(k))
    return dict(titel=t, slug=sl, kurz=kurz, bilder=[], zugang=[], inhalt=[], vtitel='', vsub='', vhinweis=[], events=[])


def lies(pfad):
    seiten, v, s, alt = [], None, None, ''
    for block in re.split(r'\n\s*\n', pfad.read_text(encoding='utf-8')):
        zeilen = [z for z in block.strip().split('\n') if z.strip()]
        if not zeilen:
            continue
        z = zeilen[0]
        if z.startswith('#~'):
            t = z[3:]
            if t.startswith('Schutzgemeinschaft'):
                s = neu('Schutzgemeinschaft Deutscher Wald Köln e. V. (SDW)')
                seiten.append(s)
            elif t.startswith('Deutscher Wald'):
                pass
            elif not s['vtitel']:
                s['inhalt'].append(('lead', t))
            else:
                s['vsub'] = (s['vsub'] + ' ' + t).strip()
            continue
        if z.startswith('# Veranstaltung'):
            if s['slug'] == 'gruene-schule-flora':
                s = seiten[-2]
            s['vtitel'], v = z[2:], None
            continue
        if z.startswith('# '):
            s, v = neu(z[2:]), None
            seiten.append(s)
            zeilen = zeilen[1:]
        elif z.startswith('## '):
            v = dict(titel=z[3:], seite=s['slug'], termine=[], zeitraum=None, kosten='', anmeldung='', familie=False,
                     zugang=[], bilder=[], inhalt=[], felder=[])
            s['events'].append(v)
            zeilen = zeilen[1:]
        ziel = v or s
        inhalt_ = ziel['inhalt'] if v or not s['vtitel'] else s['vhinweis']
        rest = []
        for z in zeilen:
            if not z.startswith('@'):
                rest.append(z)
                continue
            k, _, w = z[1:].partition(' ')
            if k == 'termin':
                d, _, u = w.partition(' ')
                ziel['termine'].append((dt.date.fromisoformat(d), [x.strip() for x in u.split(',') if x.strip()]))
            elif k == 'zeitraum':
                d, _, t = w.partition(' | ')
                d = d.split()
                ziel['zeitraum'] = (dt.date.fromisoformat(d[0]), dt.date.fromisoformat(d[1]), t)
            elif k == 'bild':
                ziel['bilder'].append(tuple(w.split(' | ', 1)))
            elif k == 'familie':
                ziel['familie'] = True
            elif k == 'zugang' and not v and ('Flora:' in alt or 'zusätzlich' in alt):
                inhalt_.append(('zugang', w.split()))
            elif k == 'zugang':
                ziel['zugang'] = w.split()
            else:
                ziel[k] = w
        alt = block
        if not rest:
            continue
        z = rest[0]
        if z.startswith('### '):
            inhalt_.append(('h', z[4:]))
        elif z.startswith('- '):
            inhalt_.append(('liste', [x[2:] for x in rest]))
        elif z.startswith('| '):
            f = []
            for x in rest:
                a, _, w = x[2:].partition(': ')
                f.append((a + ':', w.split(' // ')))
            if v:
                v['felder'] += f
            inhalt_.append(('felder', f))
        else:
            inhalt_.append(('p', ' '.join(rest)))
    return seiten


# ---------- Bausteine ----------
def symbol(n):
    if n in karte.SYMBOLE:
        return '0 0 64 64', karte.SYMBOLE[n]
    roh = (HIER / 'symbole' / f'{n}.svg').read_text(encoding='utf-8')
    return re.search(r'viewBox="([^"]+)"', roh)[1], re.sub(r'^<svg[^>]*>|</svg>$', '', roh)


def sprite(namen):
    if not namen:
        return ''
    return '<svg class="versteckt" aria-hidden="true">' + ''.join(
        '<symbol id="s-%s" viewBox="%s">%s</symbol>' % (n, *symbol(n)) for n in sorted(namen)) + '</svg>'


def weich(t):
    """Trennstellen für lange Wörter in großen Überschriften."""
    for w in ('Schutz|gemeinschaft', 'Wildtier|auffang|station', 'Umwelt|bildungs|zentrum', 'Greifvogel|station', 'Natur|erlebnis|garten', 'Forst|botanischer'):
        t = t.replace(w.replace('|', ''), w.replace('|', '\u00ad'))
    return E(t)


def motiv(n):
    return f'<svg class="motiv" aria-hidden="true"><use href="#s-{n}"/></svg>'


def motiv_von(v):
    """Symbol einer Veranstaltung, sonst das des Ortes."""
    return next((x for a, x in karte.EVENT.items() if v.get('id', '').startswith(a)), karte.SEITE[v['seite']][1])


def svg(n, beschriftung=''):
    if beschriftung:
        return f'<svg class="sym" role="img" aria-label="{E(beschriftung)}"><title>{E(beschriftung)}</title><use href="#s-{n}"/></svg>'
    return f'<svg class="sym" aria-hidden="true"><use href="#s-{n}"/></svg>'


def zugang(namen):
    if not namen:
        return ''
    return '<ul class="zugang">' + ''.join(f'<li>{svg(n)}<span>{E(SYMBOL[n][0])}</span></li>' for n in namen) + '</ul>'


def felder(f):
    return '<dl class="felder">' + ''.join(
        f'<div><dt>{E(a)}</dt><dd>' + '<br>'.join(text(x.strip()) for x in w) + '</dd></div>' for a, w in f) + '</dl>'


def inhalt(bloecke, h):
    aus = ''
    for k, w in bloecke:
        if k == 'h':
            aus += f'<h{h}>{E(w)}</h{h}>\n'
        elif k == 'lead':
            aus += f'<p class="lead">{E(w)}</p>\n'
        elif k == 'p':
            aus += f'<p>{text(w)}</p>\n'
        elif k == 'liste':
            aus += '<ul>' + ''.join(f'<li>{text(x)}</li>' for x in w) + '</ul>\n'
        elif k == 'zugang':
            aus += zugang(w)
        else:
            aus += felder(w) + '\n'
    return aus


def titel(t):
    """Trennt die Art („Botanische Themenführung“) vom eigentlichen Titel."""
    m = re.match(r'(Botanische (?:Themenführung|Familienführung|Führung)|Ausstellung): (.*)', t)
    return (m[1], m[2]) if m else ('', t)


def uhr(u):
    if not u:
        return 'Uhrzeit wird noch bekannt gegeben'
    return ' und '.join(' bis '.join(y.lstrip('0').replace(':00', '') for y in x.split('-')) for x in u) + ' Uhr'


def bild(b, r, faul=True):
    datei, alt = b
    w, h = (x & 0x3fff for x in struct.unpack('<HH', (ZIEL / 'bilder' / datei).read_bytes()[26:30]))  # Maße aus dem WebP-Kopf
    return f'<img src="{r}bilder/{datei}" alt="{E(alt)}" width="{w}" height="{h}"{" loading=lazy" if faul else ""}>'


NAV = [('index.html', 'Termine'), ('orte.html', 'Orte und Themen'), ('barrierefreiheit.html', 'Barrierefreiheit'),
       ('vorwort.html', 'Vorwort'), ('kontakt.html', 'Kontakt')]


def seite(pfad, t, body, akt='', sym=(), js=False, desc=''):
    r = '../' if '/' in pfad else ''
    nav = ''.join(f'<li><a href="{r}{u}"{" aria-current=page" if u == akt else ""}>{n}</a></li>' for u, n in NAV)
    kopf = f'{t} – Veranstaltungsprogramm 2027' if t else 'Veranstaltungsprogramm 2027'
    vb, pfade = symbol('logo')
    doc = f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(kopf)} – Stadt Köln</title>
<meta name="description" content="{E(desc or 'Veranstaltungsprogramm 2027 des Amtes für Landschaftspflege und Grünflächen der Stadt Köln')}">
<meta name="theme-color" content="#e30613">
<link rel="icon" href="data:,">
<link rel="stylesheet" href="{r}assets/stil.css">
</head>
<body>
<a class="sprung" href="#inhalt">Zum Inhalt springen</a>
{sprite(sym)}
<header class="kopf">
<div class="rahmen">
<a class="marke" href="{r}index.html"><svg role="img" aria-label="Stadt Köln, zur Startseite" viewBox="{vb}" fill="currentColor">{pfade}</svg></a>
<nav aria-label="Hauptmenü"><ul>{nav}</ul></nav>
</div>
</header>
<main id="inhalt" tabindex="-1">
{body}
</main>
<footer class="fuss">
<div class="rahmen">
<div><p><strong>Amt für Landschaftspflege und Grünflächen</strong></p>
<p>Christina Kennien<br>T: <a href="tel:+4922122131803">0221 221-31803</a><br><a href="mailto:gruenflaechenamt@stadt-koeln.de">gruenflaechenamt@stadt-koeln.de</a></p></div>
<div><p><a href="{r}{PDF}">Programmheft als PDF (14 MB)</a></p><p><a href="{r}kontakt.html">Kontakt und Bildnachweis</a></p></div>
<p>Die Teilnahme an Veranstaltungen erfolgt auf eigene Gefahr.</p>
</div>
</footer>
{f'<script src="{r}assets/programm.js" defer></script>' if js else ''}
</body>
</html>
'''
    (ZIEL / pfad).parent.mkdir(exist_ok=True)
    (ZIEL / pfad).write_text(doc, encoding='utf-8', newline='\n')


# ---------- Startseite ----------
def zeile(v, t, ort, gross, klein, zeit, ziel, lang, tag='', bis='', anker='', kl=''):
    art, name = titel(t)
    kosten = {'frei': 'kostenlos'}.get(v.get('kosten', ''), v.get('kosten', ''))
    anm = {'ja': 'Anmeldung erforderlich', 'nein': 'ohne Anmeldung'}.get(v.get('anmeldung', ''), '')
    fakten = [x for x in (kosten, anm, 'für Kinder und Familien' if v.get('familie') else '') if x]
    sym = ''.join(svg(x, SYMBOL[x][0]) for x in v.get('zugang', []))
    attr = (f'data-ort="{ort["slug"]}" data-frei="{int(v.get("kosten") == "frei")}" data-ohne="{int(v.get("anmeldung") == "nein")}" '
            f'data-familie="{int(bool(v.get("familie")))}" data-voll="{int("voll" in v.get("zugang", []))}"')
    attr += (f' data-tag="{tag}"' if tag else '') + (f' data-bis="{bis}"' if bis else '') + (f' id="{anker}"' if anker else '')
    return (f'<li class="{("termin " + kl).strip()}" {attr}>'
            f'<p class="datum"><span aria-hidden="true"><b>{gross}</b> {klein}</span><span class="nurleser">{lang}</span></p>'
            f'<span class="kachel {karte.SEITE[ort["slug"]][0]}">{motiv(motiv_von({"seite": ort["slug"], **v}))}</span>'
            '<div class="was">' + (f'<p class="art">{E(art)}</p>' if art else '') +
            f'<h3><a href="orte/{ort["slug"]}.html{"#" + ziel if ziel else ""}">{E(name)}</a></h3>'
            f'<p class="wo">{E(zeit)}<br>{E(ort["kurz"])}</p></div>'
            '<div class="fakten">' + (f'<p>{"<br>".join(E(x) for x in fakten)}</p>' if fakten else '') +
            (f'<p class="symbole">{sym}</p>' if sym else '') + '</div></li>\n')


def kalender(m, tage):
    aus = (f'<table class="blatt"><caption class="nurleser">Tage mit Veranstaltungen im {MON[m - 1]}</caption><thead><tr>' +
           ''.join(f'<th scope="col"><abbr title="{x}">{x[:2]}</abbr></th>' for x in TAG) + '</tr></thead><tbody>')
    for woche in calendar.monthcalendar(JAHR, m):
        aus += '<tr>'
        for d in woche:
            if d in tage:
                n = f'{tage[d]} {"Termin" if tage[d] == 1 else "Termine"}'
                aus += (f'<td><a href="#tag-{m:02}-{d:02}" data-tag="{JAHR}-{m:02}-{d:02}" '
                        f'aria-label="{d}. {MON[m - 1]}, {n}">{d}</a></td>')
            else:
                aus += f'<td>{d or ""}</td>'
        aus += '</tr>'
    return aus + '</tbody></table>'


def laufend(v, m, ort):
    """Ausstellungen erscheinen in jedem Monat, in dem sie laufen."""
    a, b, t = v['zeitraum']
    mitte = 'Mitte' in t
    if a.month == m:
        g = f'ab {"Mitte" if mitte else str(a.day) + "."} {MON[m - 1]}'
    elif b.month == m:
        g = f'bis {"Ende" if mitte else str(b.day) + "."} {MON[m - 1]}'
    else:
        g = f'im {MON[m - 1]}'
    return zeile(v, v['titel'], ort, g, '', t, v['id'], g, bis=b.isoformat(), kl='laufend')


def kartenteil(seiten):
    """Gezeichnete Karte. Ohne JavaScript führen die Symbole direkt zu den Seiten."""
    ort = {s['slug']: s for s in seiten}

    def ziele(liste):
        aus = []
        for sl, anfang in liste:
            if anfang in ('', '*'):
                aus.append(sl)
            else:
                treffer = [f'{sl}#{v["id"]}' for v in ort[sl]['events'] if v['id'].startswith(anfang)]
                assert treffer, f'Kartenpunkt ohne Veranstaltung: {sl} {anfang}'
                aus += treffer
        return aus

    def mehrere(z):
        n = [ort[x]['kurz'] for x in z if '#' not in x]
        return f' data-namen="{E("|".join(n))}"' if len(n) > 1 else ''

    def verweis(z):
        sl, _, anker = z.partition('#')
        return f'orte/{sl}.html' + (f'#{anker}' if anker else '')

    orte = sorted(karte.ORTE.items(), key=lambda o: -o[1][3])
    lage = karte.lagen([(o[3], o[4]) for _, o in orte])
    punkte = [(k, n, sym, th, ziele(z), l, '') for (k, (n, sym, th, _, _, z)), l in zip(orte, lage)]
    # „fort-i“ darf nicht auch „fort-iv“ finden: kürzester passender Anker
    ft = {k: min((v['id'] for v in ort[karte.FT]['events'] if v['id'].startswith(a)), key=len) for k, (_, _, _, a) in karte.STATIONEN.items()}
    ft.update({k: next(v['id'] for v in ort[karte.FT]['events'] if v['id'] == a or v['id'].startswith(a + '-'))
               for k, (_, _, _, a) in karte.STATIONEN.items() if a.startswith('fort-')})
    stat = sorted(karte.STATIONEN.items(), key=lambda o: -o[1][1])
    lage = karte.lagen([(o[1], o[2]) for _, o in stat])
    punkte += [(k, o[0], 'fahrrad' if k == 'ft-rad' else 'turm', 'festung', [f'{karte.FT}#{ft[k]}'], l, ' station') for (k, o), l in zip(stat, lage)]

    li = ''
    for k, n, sym, th, z, ((x, y), (mx, my)), kl in punkte:
        farbe = th.split()[0]
        li += (f'<li class="punkt {farbe}{kl}" data-thema="{th}" style="--x:{x}%;--y:{y}%;--mx:{mx}%;--my:{my}%"{" hidden" if kl else ""}>'
               f'<a href="{verweis(z[0])}" data-ziele="{" ".join(z)}"{mehrere(z)}>{motiv(sym)}<span>{E(n)}</span></a></li>\n')
    knoepfe = '<button type="button" aria-pressed="true" data-thema="">Alles</button>' + ''.join(
        f'<button type="button" aria-pressed="false" data-thema="{k}" class="{k}">{motiv(x)}{t}</button>'
        for (k, t), x in zip(karte.THEMEN.items(), ('tulpe', 'eiche', 'eule', 'turm', 'fahrrad', 'efeu')))
    namen = {s['slug']: s['kurz'] for s in seiten}
    ohne = ', '.join(f'<a href="{u}">{E(n)}</a>' for u, n in (
        ('orte/ein-wald-fuer-koeln.html', namen['ein-wald-fuer-koeln']), (f'orte/{karte.SDW}.html', namen[karte.SDW]),
        ('orte/tag-des-baumes.html#koelner-strassenbaeume', 'Kölner Straßenbäume')))
    return f'''<section class="karte" id="karte" aria-labelledby="h-karte"><div class="rahmen">
<h2 class="gross" id="h-karte">Wo ist was?</h2>
<div class="themen" id="themen" role="group" aria-label="Thema auf der Karte wählen" hidden>{knoepfe}</div>
<div class="kartenfeld">
<div class="plan"><img src="bilder/karte.svg" width="1000" height="1012" alt="Gezeichnete Karte von Köln mit Rhein, Dom, Wäldern und Parks" loading="lazy">
<ul class="punkte" id="punkte" role="list">
{li}</ul></div>
<div class="neben"><div id="tafel" class="tafel" hidden></div><div id="ortsliste" class="ortsliste"></div></div>
</div>
<p class="klein">Die Symbole zeigen die ungefähre Lage. Nicht auf der Karte: {ohne}. <span>Kartengrundlage: © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap-Mitwirkende</a></span></p>
</div></section>'''


def start(seiten):
    ort = {s['slug']: s for s in seiten}
    ev = [v for s in seiten for v in s['events']]
    monate, nav, anzahl = '', '', 0
    for m in range(1, 13):
        name, kennung = MON[m - 1], slug(MON[m - 1])
        liste, tage, gesehen = [], {}, set()
        for v in ev:
            for d, u in v['termine']:
                if d.month == m:
                    liste.append((d, u, v))
                    tage[d.day] = tage.get(d.day, 0) + 1
        liste.sort(key=lambda x: (x[0], x[1] or ['99']))
        z = ''.join(laufend(v, m, ort[v['seite']]) for v in ev if v['zeitraum'] and v['zeitraum'][0].month <= m <= v['zeitraum'][1].month)
        for d, u, v in liste:
            z += zeile(v, v['titel'], ort[v['seite']], f'{d.day}.', TAG[d.weekday()][:2], uhr(u), v['id'],
                       f'{TAG[d.weekday()]}, {d.day}. {name}', tag=d.isoformat(),
                       anker='' if d in gesehen else f'tag-{m:02}-{d.day:02}')
            gesehen.add(d)
        anzahl += len(liste)
        monate += (f'<section class="monat m{m}" id="{kennung}" aria-labelledby="h-{m}"><div class="links"><h2 id="h-{m}">{name}</h2>'
                   f'{kalender(m, tage)}</div><ul class="liste" role="list">\n{z}</ul></section>\n')
        nav += f'<li><a href="#{kennung}"><abbr title="{name}">{name if len(name) < 5 else name[:3]}</abbr></a></li>'
    reg = ''.join(zeile(v, t, ort[s], g, '', z, a, l, kl='regel') for g, l, t, z, s, a, v in REGELM)
    mit = {r[4] for r in REGELM} | {s['slug'] for s in seiten if s['events']}
    optionen = ''.join(f'<option value="{s["slug"]}">{E(s["kurz"])}</option>' for s in seiten if s['slug'] in mit)
    haken = ''.join(f'<label><input type="checkbox" name="{n}"> {t}</label>' for n, t in (
        ('familie', 'Für Kinder und Familien'), ('frei', 'Kostenlos'), ('ohne', 'Ohne Anmeldung'),
        ('voll', 'Für Rollstuhlfahrer*innen voll zugänglich')))
    body = f'''<div class="auftakt">
<div class="rahmen">
<div class="plakat"><p class="spruch">Mehr Schatten, <span>mehr Abkühlung</span> und mehr Orte zum Durchatmen.</p>
<p class="wege"><a href="#karte">Zur Karte</a> <a href="#termine">Zu den Terminen</a></p></div>
<picture><source media="(max-width: 40rem)" srcset="bilder/start-klein.webp"><img src="bilder/start.webp" width="2200" height="1563" alt="Die Schaugewächshäuser im Botanischen Garten spiegeln sich in einem Teich" fetchpriority="high"></picture>
<div class="rotfeld"><h1>Veranstaltungs&shy;programm 2027</h1><p>Amt für Landschaftspflege und&nbsp;Grünflächen</p></div>
</div>
<div class="blattwerk" aria-hidden="true">{''.join(motiv(x) for x in ('falter', 'igel', 'eule', 'biene'))}</div>
</div>
{kartenteil(seiten)}
<div class="rahmen" id="termine"><h2 class="gross">Termine</h2>
<form class="filter" id="filter" role="search" aria-label="Veranstaltungen filtern" hidden>
<div class="feld"><label for="suche">Suchen</label><input type="search" id="suche" name="suche" autocomplete="off"></div>
<div class="feld"><label for="ort">Ort oder Thema</label><select id="ort" name="ort"><option value="">Alle</option>{optionen}</select></div>
<fieldset><legend class="nurleser">Merkmale</legend>{haken}<label id="vorbei-feld" hidden><input type="checkbox" name="vorbei"> Vergangene Termine zeigen</label></fieldset>
<p class="stand"><span id="stand" role="status"></span> <button type="reset" id="leeren" hidden>Filter zurücksetzen</button></p>
</form>
<nav class="jahr" aria-label="Monate"><ul>{nav}<li class="breit"><a href="#regelmaessig">Regelmäßig</a></li></ul></nav>
<p class="keine" id="keine" hidden>Zu dieser Auswahl gibt es keine Veranstaltung.</p>
{monate}
<section class="monat" id="regelmaessig" aria-labelledby="h-r"><div class="links"><h2 id="h-r">Regelmäßig</h2></div><ul class="liste" role="list">
{reg}</ul></section>
</div>'''
    seite('index.html', '', body, 'index.html', {x for v in ev for x in v['zugang']} | {'hilfe'} | set(karte.SYMBOLE), True)
    return anzahl


# ---------- Orte und Themen ----------
def erster_tag(v):
    return v['termine'][0][0] if v['termine'] else v['zeitraum'][0] if v['zeitraum'] else dt.date(JAHR, 1, 1)


def veranstaltung(v, kurz):
    art, name = titel(v['titel'])
    extra, bl = standard(v), list(v['inhalt'])
    if extra:
        i = next(i for i, x in enumerate(bl) if x[0] == 'felder')
        bl[i] = ('felder', bl[i][1] + extra)
    treff = next((' '.join(w) for a, w in v['felder'] + extra if a in ('Treffpunkt:', 'Ort:')), kurz)
    termine = '|'.join(f'{d.isoformat()} {x}'.strip() for d, u in v['termine'] for x in (u or ['']))
    return (f'<article id="{v["id"]}" data-termine="{termine}" data-treff="{E(treff)}">' +
            f'<span class="kachel {karte.SEITE[v["seite"]][0]}">{motiv(motiv_von(v))}</span>' +
            (f'<p class="art">{E(art)}</p>' if art else '') + f'<h3>{E(name)}</h3>\n' + inhalt(bl, 4) + zugang(v['zugang']) +
            ''.join(f'<figure>{bild(x, "../")}</figure>' for x in v['bilder']) + '</article>\n')


def ortsseite(s):
    n = len(s['events'])
    sym = set(s['zugang']) | {x for k, w in s['inhalt'] if k == 'zugang' for x in w} | {x for v in s['events'] for x in v['zugang']}
    farbe, mot = karte.SEITE[s['slug']]
    sym |= {mot} | {motiv_von(v) for v in s['events']}
    b = f'<div class="band {farbe}"><div class="rahmen"><div><p class="zurueck"><a href="../orte.html">Alle Orte und Themen</a></p><h1>{weich(s["titel"])}</h1>'
    if n:
        b += f'<p class="hin"><a href="#veranstaltungen">{"Zur Veranstaltung" if n == 1 else f"Zu den {n} Veranstaltungen"}</a></p>'
    b += f'</div>{motiv(mot)}</div></div>'
    if s['bilder']:
        b += f'<div class="rahmen kopfbild">{bild(s["bilder"][0], "../", False)}</div>'
    if s['inhalt']:
        b += f'<div class="rahmen schmal text">{inhalt(s["inhalt"], 2)}{zugang(s["zugang"])}'
        b += ''.join(f'<figure>{bild(x, "../")}</figure>' for x in s['bilder'][1:]) + '</div>'
    if n:
        b += f'<section class="rahmen schmal events" id="veranstaltungen"><h2 class="vtitel">{E(s["vtitel"] or "Veranstaltung 2027")}'
        b += (f' <span>{E(s["vsub"])}</span>' if s['vsub'] else '') + '</h2>'
        if s['vhinweis']:
            b += f'<div class="hinweis">{inhalt(s["vhinweis"], 3)}</div>'
        b += ''.join(veranstaltung(v, s['kurz']) for v in sorted(s['events'], key=erster_tag)) + '</section>'
    b += '<div class="rahmen schmal"><p class="alle"><a href="../index.html">Alle Termine 2027</a></p></div>'
    seite(f'orte/{s["slug"]}.html', s['kurz'], b, 'orte.html', sym, n > 0, next((w for k, w in s['inhalt'] if k == 'p'), '')[:155])


def main():
    seiten = lies(HIER / 'programm.txt')
    for s in seiten:
        belegt = set()
        for v in s['events']:
            k = slug(titel(v['titel'])[1])
            if k in belegt:
                k += '-' + erster_tag(v).strftime('%m-%d')
            belegt.add(k)
            v['id'] = k
        ortsseite(s)
    n = start(seiten)

    li = ''
    for s in seiten:
        b = next(iter(s['bilder'] + [x for v in s['events'] for x in v['bilder']]), None)
        z = len(s['events'])
        info = f'{z} {"Veranstaltung" if z == 1 else "Veranstaltungen"} 2027' if z else 'Regelmäßige Führungen' if any(r[4] == s['slug'] for r in REGELM) else 'Informationen'
        farbe, mot = karte.SEITE[s['slug']]
        li += (f'<li class="{farbe}">' + (bild((b[0], ''), '') if b else '<span class="platz" aria-hidden="true"></span>') +
               motiv(mot) + f'<div><h2><a href="orte/{s["slug"]}.html">{weich(s["kurz"])}</a></h2><p>{info}</p></div></li>\n')
    seite('orte.html', 'Orte und Themen', f'<div class="rahmen"><h1>Orte und Themen</h1><ul class="orte" role="list">{li}</ul></div>', 'orte.html', {x[1] for x in karte.SEITE.values()})

    d = ''.join(f'<div>{svg(k)}<div><h2>{E(a)}</h2>' + (f'<p>{E(t)}</p>' if t else '') + '</div></div>' for k, (_, a, t) in SYMBOL.items())
    seite('barrierefreiheit.html', 'Barrierefreiheit',
          f'<div class="rahmen schmal"><h1>Barrierefreiheit</h1><div class="legende">{d}</div>'
          '<h2>Hinweis</h2><p>Die Teilnahme an Veranstaltungen erfolgt auf eigene Gefahr.</p></div>', 'barrierefreiheit.html', set(SYMBOL))

    p = [x.strip() for x in (HIER / 'vorwort.txt').read_text(encoding='utf-8').split('\n\n') if x.strip()]
    vt = ''.join(f'<p>{E(x)}</p>' for x in p[:p.index('Ihr')]).replace('innen, liebe', 'innen,<br>liebe')
    amt = 'Beigeordneter für Klima, Umwelt, Grün und Liegenschaften'
    seite('vorwort.html', 'Vorwort', f'''<div class="rahmen vorwort"><figure><img src="bilder/wolfgramm.webp" width="401" height="475" alt="Porträt von William Wolfgramm"><figcaption><strong>William Wolfgramm</strong><br>{amt}</figcaption></figure>
<div class="text"><h1>Vorwort</h1>{vt}<p>Ihr</p><img src="bilder/unterschrift.webp" width="600" height="208" alt="Unterschrift William Wolfgramm" class="unterschrift"><p>William Wolfgramm<br>{amt}</p></div></div>
<div class="rahmen paar"><img src="bilder/titel.webp" width="1200" height="1701" alt="Tropische Pflanzen unter dem Glasdach des Schaugewächshauses" loading="lazy"><img src="bilder/seite-134.webp" width="1200" height="1700" alt="Großblättrige Pflanzen und Felsen an einem Wasserbecken im Schaugewächshaus" loading="lazy"></div>''', 'vorwort.html')

    nachweis = ['Titelbild: Matthias Meurer', 'S. 4 Frau Goyert', 'S. 8/9 Matthias Meurer', 'S. 32 Daniel Heidenbluth', 'S. 53 Thilo Schmülgen',
                'S. 63, 67 Fortis Colonia e. V.', 'S. 72/73 Förderverein Freiluga', 'S. 91 Lindenthaler Tierpark', 'Alle weiteren Bilder: © Stadt Köln']
    seite('kontakt.html', 'Kontakt und Bildnachweis', '<div class="rahmen schmal text"><h1>Kontakt</h1>' + felder([
        ('Kontakt:', ['Christina Kennien']), ('Telefon:', ['0221 221-31803']), ('Fax:', ['F: 0221 221-23867']),
        ('E-Mail:', ['gruenflaechenamt@stadt-koeln.de']),
        ('Internet:', ['www.stadt-koeln.de/leben-in-koeln/freizeit-natur-sport/wald/veranstaltungsprogramm-gruenflaechen'])]) +
        '<p>Amt für Landschaftspflege und Grünflächen<br>Amt für Presse- und Öffentlichkeitsarbeit</p>'
        '<h2>Gestaltung und Druck des Programmhefts</h2><p>Zentrale Dienste der Stadt Köln<br>13-HA/522-26/67/1.000/11.2026</p>'
        '<h2>Bildnachweis</h2><p>Die Seitenzahlen beziehen sich auf das gedruckte Programmheft.</p><ul>' +
        ''.join(f'<li>{text(x)}</li>' for x in nachweis) + '</ul></div>', 'kontakt.html')
    print(len(seiten), 'Orte und Themen,', sum(len(s['events']) for s in seiten), 'Veranstaltungen,', n, 'Termine')


if __name__ == '__main__':
    main()
