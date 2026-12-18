"""Orte, Symbole und Lage für die gezeichnete Karte. Wird von bauen.py benutzt.

Neuer Ort: in ORTE eine Zeile ergänzen. Breite und Länge sind normale Koordinaten.
"""
import math

# Kartenausschnitt, passend zu symbole/karte.svg
LA0, LA1, LO0, LO1 = 50.868, 51.072, 6.825, 7.145
W, H = 1000, 1012

THEMEN = {  # Kürzel: Beschriftung
    'garten': 'Gärten und Parks', 'wald': 'Wald', 'tiere': 'Tiere', 'festung': 'Festungstage',
    'rad': 'Radtouren', 'friedhof': 'Friedhöfe',
}

SDW = 'schutzgemeinschaft-deutscher-wald'
FT = 'koelner-festungstage'
# Kürzel: (Name, Symbol, Themen, Breite, Länge, [(Seite, Anfang des Ankers oder '*' für alle oder '' nur Seite)])
ORTE = {
    'flora': ('Flora und Botanischer Garten', 'palme', 'garten', 50.9600, 6.9710, [('botanischer-garten', '*'), ('gruene-schule-flora', '')]),
    'finkens': ('Finkens Garten', 'biene', 'garten tiere', 50.8886, 6.9853, [('finkens-garten', '*')]),
    'forstbot': ('Forstbotanischer Garten', 'tanne', 'garten wald', 50.8858, 6.9820, [('forstbotanischer-garten', '')]),
    'freiluga': ('Freiluga', 'zierlauch', 'garten', 50.9483, 6.8690, [('freiluga', '*')]),
    'rheinpark': ('Rheinpark', 'brunnen', 'garten', 50.9495, 6.9765, [('rheinpark', '')]),
    'gaertnerei': ('Stadtgärtnerei Köln', 'tulpe', 'garten', 50.9253, 6.9916, [('stadtgaertnerei', '*')]),
    'siebenhuegel': ('StadtNaturPark Siebenhügelpark', 'falter', 'garten tiere', 50.9620, 6.8850, [('tag-des-baumes', 'stadtnatur-')]),
    'worringen': ('Worringer Bruch', 'eiche', 'wald', 51.0545, 6.8510, [('tag-des-waldes', 'worringer-')]),
    'duennwald': ('Dünnwalder Wald', 'fahrrad', 'wald rad', 50.9986, 7.0546, [('tag-des-waldes', 'fahrradtour-')]),
    'wildpark': ('Wildpark Dünnwald', 'wisent', 'tiere wald', 50.9940, 7.0478, [('wildpark-duennwald', '')]),
    'rheinbogen': ('Weißer Rheinbogen', 'weide', 'wald', 50.8912, 7.0050, [('tag-des-baumes', 'forst-weisser')]),
    'waldlabor': ('Waldlabor', 'setzling', 'wald', 50.9157, 6.8756, [('tag-des-baumes', 'forst-fuehrung')]),
    'arboretum': ('Arboretum im Kölner Grüngürtel', 'blatt', 'wald', 50.9219, 6.8748, [(SDW, 'arboretum')]),
    'stadtwald': ('Kölner Stadtwald', 'eiche', 'wald', 50.9285, 6.9085, [(SDW, 'der-koelner-stadtwald')]),
    'tierpark': ('Lindenthaler Tierpark', 'hirsch', 'tiere', 50.9293, 6.8972, [('lindenthaler-tierpark', '')]),
    'adenauer': ('Adenauer Weiher', 'fledermaus', 'tiere', 50.9309, 6.8779, [(SDW, 'unterwegs-mit')]),
    'leidenhausen': ('Gut Leidenhausen', 'eule', 'wald tiere', 50.8967, 7.0969, [
        ('gut-leidenhausen', '*'), (SDW, 'greifvoegel'), (SDW, 'leidenhausener'), (SDW, 'natur-'),
        ('greifvogelstation', ''), ('wildtierauffangstation', ''), ('haus-des-waldes', ''), ('waldschule', '')]),
    'ostfriedhof': ('Ostfriedhof', 'efeu', 'friedhof', 50.9634, 7.0798, [('friedhoefe', '*')]),
    'westfriedhof': ('Krematorium auf dem Westfriedhof', 'kerze', 'friedhof', 50.9711, 6.8805, [('krematorium', '')]),
    'rad-rechts': ('Radführung im Rechtsrheinischen', 'fahrrad', 'rad', 50.9066, 7.0151, [(SDW, 'radfuehrung-wald-und-wiesenguertel-im-rechts')]),
    'rad-links': ('Radführung im Linksrheinischen', 'fahrrad', 'rad', 50.9735, 6.8770, [(SDW, 'radfuehrung-wald-und-wiesenguertel-im-links')]),
    'festung': ('Kölner Festungstage', 'turm', 'festung', 50.9305, 6.9510, [(FT, '*')]),
}
# Einzelne Stationen, sichtbar nach Auswahl von „Festungstage“
STATIONEN = {
    'ft-funken': ('Eröffnung bei den Blauen Funken', 50.9256, 6.9475, 'eroeffnung'),
    'ft-prinzen': ('Turm der Prinzengarde', 50.9250, 6.9495, 'turm-der'),
    'ft-3b': ('Zwischenwerk IIIb', 50.9842, 6.8702, 'zwischenwerk-iiib'),
    'ft-burgen': ('Burgen im Rechtsrheinischen', 50.9768, 7.0725, 'burgen'),
    'ft-4': ('Fort IV', 50.9212, 6.9474, 'fort-iv'),
    'ft-3': ('Fort III', 50.9165, 6.9609, 'kleines'),
    'ft-6': ('Fort VI', 50.9146, 6.8915, 'fort-vi'),
    'ft-10': ('Fort X', 50.9402, 7.0359, 'fort-x'),
    'ft-bunker': ('Tiefbunker Nippes', 50.9644, 6.9448, 'tiefbunker'),
    'ft-5a': ('Zwischenwerk Va', 50.9483, 6.8690, 'zwischenwerk-va'),
    'ft-1': ('Fort I', 50.9171, 6.9660, 'fort-i'),
    'ft-roemer': ('Römische Stadtmauer', 50.9409, 6.9561, 'roemische'),
    'ft-rad': ('Radtour Äußerer Grüngürtel', 50.8909, 6.9899, 'radtour'),
    'ft-5': ('Fort V', 50.9265, 6.9369, 'fort-v'),
}

# Farbe und Symbol je Seite (Kopfbereich der Ortsseiten)
SEITE = {
    'finkens-garten': ('pink', 'biene'), 'botanischer-garten': ('laub', 'palme'), 'gruene-schule-flora': ('sonne', 'setzling'),
    'forstbotanischer-garten': ('moos', 'tanne'), FT: ('ton', 'turm'), 'freiluga': ('flieder', 'zierlauch'),
    'friedhoefe': ('himmel', 'efeu'), 'wildtierauffangstation': ('sonne', 'igel'), 'greifvogelstation': ('himmel', 'eule'),
    'tag-des-waldes': ('moos', 'eiche'), 'tag-des-baumes': ('laub', 'blatt'), 'krematorium': ('himmel', 'kerze'),
    'lindenthaler-tierpark': ('sonne', 'hirsch'), 'rheinpark': ('himmel', 'brunnen'), 'stadtgaertnerei': ('pink', 'tulpe'),
    'gut-leidenhausen': ('ton', 'eule'), 'haus-des-waldes': ('moos', 'eiche'), 'waldschule': ('sonne', 'blatt'),
    'ein-wald-fuer-koeln': ('laub', 'setzling'), SDW: ('moos', 'eiche'), 'wildpark-duennwald': ('ton', 'wisent'),
}
# Symbol einzelner Veranstaltungen: Anfang des Ankers
EVENT = {
    'ausgerechnet': 'setzling', 'weihnachtsbaum': 'tanne', 'mehr-als-oh': 'tanne', 'naechtliche': 'falter', 'fahrradtour': 'fahrrad',
    'radfuehrung': 'fahrrad', 'radtour': 'fahrrad', 'unterwegs-mit': 'fledermaus', 'greifvoegel': 'eule', 'stadtnatur': 'falter',
    'forst-weisser': 'weide', 'forst-fuehrung': 'setzling', 'arboretum': 'blatt', 'mittelalterliches': 'kuerbis', 'waldweihnacht': 'tanne',
    'kamelien': 'bluete', 'dahlien': 'bluete', 'fruehjahr': 'tulpe', 'fruehling': 'tulpe', 'essbare': 'bluete', 'koeniginnen': 'bluete',
    'kakteen': 'kaktus', 'pflanzen-der-tropen-und-wuesten': 'kaktus', 'von-den-tropen': 'kaktus', 'alt-wie': 'eiche', 'die-riesen': 'eiche',
    'mein-freund': 'eiche', 'feuer': 'eiche', 'natur-und-kunst': 'brunnen', 'herbst': 'blatt', 'kraeuter': 'setzling', 'mariae': 'bluete',
    'heilpflanzen': 'setzling', 'die-gruene-apotheke': 'setzling', 'lernwerkstatt': 'igel', 'raeucherkult': 'tanne', 'exotischer': 'bluete',
    'symbiosen': 'biene', 'botanische-mittagspause': 'blatt', 'botanischer-feierabend': 'blatt',
}

# Scherenschnitt-Symbole, 64 × 64. Farbklassen: g Grün, h Hellgrün, r Rot, y Gelb, p Rosa, w Weiß, k Dunkel, b Blau, o Orange
SYMBOLE = {
    'palme': '<path class="k" d="M30 30q-1 14-6 30h11q1-16-1-30z"/><path class="g" d="M32 30Q20 12 5 22q15-2 27 8zM32 30Q44 12 59 22q-15-2-27 8zM32 30Q12 26 7 43q12-12 25-13zM32 30q20-4 25 13-12-12-25-13zM32 30Q22 10 31 3q8 9 1 27z"/><circle class="r" cx="28" cy="33" r="3.5"/><circle class="r" cx="36" cy="33" r="3.5"/>',
    'biene': '<path class="w" d="M30 26Q12 4 20 4q12 0 14 22zM36 26Q40 4 50 8q7 6-10 18z"/><ellipse class="y" cx="33" cy="36" rx="21" ry="13"/><path class="k" d="M24 24.500q-4 11 0 23l6 1.300q-4-12 0-25.600zM37 23.300q-4 12 0 25.500l6-1.600q-3-11 0-22.500zM12 36l-8 2 8 3z"/><circle class="k" cx="49" cy="34" r="2"/><path class="l" d="M50 25q2-7 8-7M53 28q4-4 8-2"/>',
    'tanne': '<path class="k" d="M28 50h8v11h-8z"/><path class="g" d="M32 2 18 21h7L12 36h9L6 53h52L43 36h9L39 21h7z"/><path class="h" d="M32 2v51h26L43 36h9L39 21h7z"/>',
    'zierlauch': '<path class="g" d="M30 30h4v32h-4zM32 62Q14 58 12 42q16 4 20 20zM32 62q18-4 20-20-16 4-20 20z"/><path class="f" d="M32 2l4 9 8-6 0 10 10-1-5 9 9 4-9 4 4 9-10-2-2 10-7-7-7 7-2-10-10 2 5-9-10-3 10-4-5-9 10 1 0-10 8 6z"/><circle class="p" cx="33" cy="22" r="7"/>',
    'brunnen': '<path class="b" d="M30 34Q30 10 16 12 6 14 8 32h5q-2-15 4-15 8 0 8 17zM34 34Q34 10 48 12q10 2 8 20h-5q2-15-4-15-8 0-8 17z"/><circle class="b" cx="32" cy="7" r="4"/><path class="w" d="M6 36h52q-3 14-19 15v6h8v5H17v-5h8v-6Q9 50 6 36z"/>',
    'tulpe': '<path class="g" d="M30 30h4v32h-4zM32 60Q10 56 10 34q20 6 22 26zM32 60q22-4 22-26-20 6-22 26z"/><path class="r" d="M15 6l9 8 8-12 8 12 9-8q5 28-17 28T15 6z"/><path class="p" d="M32 2l8 12q0 14-8 20-8-6-8-20z"/>',
    'falter': '<path class="o" d="M31 30Q22 4 6 10q-5 18 22 24zM33 30Q42 4 58 10q5 18-22 24z"/><path class="y" d="M30 33Q8 34 14 52q10 8 17-16zM34 33q22 1 16 19-10 8-17-16z"/><circle class="k" cx="15" cy="18" r="3.500"/><circle class="k" cx="49" cy="18" r="3.500"/><path class="k" d="M29.500 22h5v30h-5z"/><path class="l" d="M31 22q-2-9-9-12M33 22q2-9 9-12"/>',
    'eiche': '<path class="k" d="M28 36h9l3 25H24z"/><path class="g" d="M32 3q10-3 13 6 12 0 11 11 8 8-1 15 0 9-11 8-6 7-12 1-7 6-13-1-11 1-11-8-9-7-1-15-1-11 11-11 4-9 14-6z"/><path class="h" d="M33 3q9-2 12 6 12 0 11 11 8 8-1 15 0 9-11 8-6 7-11 1z"/><path class="l" d="M32 46V24M32 34l9-8M32 30l-8-7"/>',
    'wisent': '<path class="k" d="M9 4Q4 22 19 23l26 0Q60 22 55 4q-3 10-13 10H22Q12 14 9 4z"/><path class="t" d="M16 16q16-8 32 0l7 10-9 4q2 15-5 24-9 10-18 0-7-9-5-24l-9-4z"/><path class="w" d="M23 47q9-6 18 0-1 12-9 12t-9-12z"/><circle class="k" cx="24" cy="32" r="2.600"/><circle class="k" cx="40" cy="32" r="2.600"/><circle class="k" cx="28.500" cy="50" r="1.700"/><circle class="k" cx="35.500" cy="50" r="1.700"/>',
    'weide': '<path class="k" d="M28 22h8l3 34H25z"/><path class="h" d="M32 4Q8 4 5 48q5 2 7-4 1 8 5 8 3-2 3-12 2 6 5 6 3-4 3-18h8q0 14 3 18 3 0 5-6 0 10 3 12 4 0 5-8 2 6 7 4Q56 4 32 4z"/><path class="b" d="M4 55q7-5 14 0t14 0 14 0 14 0v7H4z"/>',
    'setzling': '<path class="g" d="M30 26h4v22h-4z"/><path class="h" d="M31 30Q8 32 5 10q24-2 26 20z"/><path class="g" d="M33 26q0-24 26-22 0 24-26 22z"/><path class="t" d="M8 48q24-9 48 0l-5 13H13z"/>',
    'blatt': '<path class="g" d="M8 56Q0 14 56 5q4 52-40 48l-5 8-5-2z"/><path class="h" d="M11 54Q22 24 56 5q4 52-40 48z"/><path class="l" d="M9 58Q22 30 46 15M20 41l0-14M29 31l1-13M22 40l17 1M32 29l15 0"/>',
    'hirsch': '<path class="l s" d="M24 26Q10 22 9 4M15 18 5 17M11 11l8-5M40 26Q54 22 55 4M49 18l10-1M53 11l-8-5"/><path class="o" d="M20 26l-14-1q3 10 15 10zM44 26l14-1q-3 10-15 10z"/><path class="o" d="M20 24q12-6 24 0l0 14-6 18q-6 7-12 0l-6-18z"/><path class="w" d="M27 47h10l-1 9q-4 4-8 0z"/><circle class="k" cx="25" cy="35" r="2.500"/><circle class="k" cx="39" cy="35" r="2.500"/><path class="k" d="M28 50h8l-4 5z"/>',
    'fledermaus': '<path class="k" d="M27 22l-3-11 8 6 8-6-3 11Q44 10 61 14q-6 8-4 20-9-3-12 5-6-3-13 13-7-16-13-13-3-8-12-5 2-12-4-20 17-4 24 8z"/><circle class="y" cx="29" cy="23" r="2"/><circle class="y" cx="35" cy="23" r="2"/><path class="y" d="M50 2q-2 7 5 9-9 3-11-4 0-5 6-5z"/>',
    'eule': '<path class="t" d="M12 4q8 5 20 5T52 4q4 14 2 30-2 24-22 26Q12 58 10 34 8 18 12 4z"/><path class="o" d="M18 36q14-6 28 0 0 19-14 22-14-3-14-22z"/><circle class="w" cx="22" cy="23" r="10"/><circle class="w" cx="42" cy="23" r="10"/><circle class="k" cx="23" cy="23" r="4.500"/><circle class="k" cx="41" cy="23" r="4.500"/><path class="y" d="M28 28h8l-4 9z"/><path class="l" d="M25 42l3 3 4-3 4 3 3-3M28 49l4 3 4-3"/>',
    'efeu': '<path class="g" d="M32 4q7 9 8 17 8-5 19-3-3 10-9 14 7 5 6 14-11 1-18-5-1 8-4 12v9h-4v-9q-3-4-4-12-7 6-18 5-1-9 6-14-6-4-9-14 11-2 19 3 1-8 8-17z"/><path class="l" d="M32 56V14M32 38 14 24M32 38l18-14M32 42l-15 2M32 42l15 2"/>',
    'kerze': '<path class="y" d="M32 2q12 14 5 21-5 4-10 0-7-7 5-21z"/><path class="o" d="M32 11q5 8 2 12h-4q-3-4 2-12z"/><path class="w" d="M23 28q9-4 18 0v28H23z"/><path class="k" d="M14 55h36v6H14zM31 22h2v6h-2z"/>',
    'fahrrad': '<circle class="l s" cx="15" cy="43" r="12"/><circle class="l s" cx="49" cy="43" r="12"/><path class="e" d="M15 43l9-20h19l6 20M24 23l9 20h-18M33 43l10-20M43 23l-2-8h8M19 18h10"/>',
    'turm': '<path class="r" d="M12 4h9v7h6V4h10v7h6V4h9v18l-5 5v34H17V27l-5-5z"/><path class="k" d="M26 61V47q6-8 12 0v14zM30.500 30h3v9h-3z"/><path class="w" d="M21 33h5v3h-5zM38 40h5v3h-5zM38 30h5v3h-5zM21 42h3v3h-3z"/>',
    'igel': '<path class="t" d="M4 46 2 36l7 1-4-10 9 4 0-11 8 6 4-10 6 8 7-8 2 10 8-3-1 9q6 4 8 12l8 6q-2 4-8 4H10z"/><path class="o" d="M40 30q10 2 12 12l10 7q-2 5-8 5H38q-5-10 2-24z"/><circle class="k" cx="49" cy="40" r="2.300"/><circle class="k" cx="61" cy="48" r="3"/><path class="k" d="M16 53h8v5h-8zM42 53h8v5h-8z"/>',
    'bluete': '<path class="g" d="M6 52q2-18 22-16-2 18-22 16zM58 52q-2-18-22-16 2 18 22 16z"/><path class="p" d="M32 3q10 0 10 10 11-4 14 6 2 9-8 13 8 8 1 15-8 6-17-4-9 10-17 4-7-7 1-15-10-4-8-13 3-10 14-6 0-10 10-10z"/><path class="r" d="M32 12q6 2 5 8 7-1 8 5 0 6-6 6 3 6-2 9-5 1-5-5-1 6-6 5-5-3-1-9-7 0-6-6 1-6 8-5-1-6 5-8z"/><circle class="y" cx="32" cy="26" r="5"/>',
    'kaktus': '<path class="g" d="M24 14q8-14 16 0v42H24z"/><path class="g" d="M24 40H15q-7-1-7-8v-8q4-5 8 0v8h8zM40 34h9v-8q4-5 8 0v8q-1 8-8 8h-9z"/><path class="l" d="M29 14v34M35 14v34"/><path class="p" d="M32 1l3 5 6-1-3 6H26l-3-6 6 1z"/><path class="o" d="M16 48h32l-4 14H20z"/>',
    'kuerbis': '<path class="g" d="M29 18q-1-10 6-15l5 4q-5 4-4 11z"/><path class="o" d="M32 17Q4 12 4 38q2 24 28 21 26 3 28-21 0-26-28-21z"/><path class="y" d="M32 17q-16 2-15 22 2 18 15 20 13-2 15-20 1-20-15-22z"/><path class="o" d="M32 17q-7 4-7 21t7 21q7-4 7-21t-7-21z"/>',
}


def punkt(la, lo):
    k = math.cos(math.radians(50.95))
    s = W / ((LO1 - LO0) * k)
    return (lo - LO0) * k * s, (LA1 - la) * s


def entzerren(punkte, abstand, fest=(413.5, 625)):
    """Schiebt zu dicht liegende Punkte behutsam auseinander. fest = Dom, bleibt frei."""
    punkte = [*punkte, fest]
    q = [list(p) for p in punkte]
    for _ in range(600):
        for i in range(len(q)):
            q[i][0] += (punkte[i][0] - q[i][0]) * .02
            q[i][1] += (punkte[i][1] - q[i][1]) * .02
            for j in range(i):
                dx, dy = q[i][0] - q[j][0] or .1, q[i][1] - q[j][1] or .1
                d = math.hypot(dx, dy)
                if d < abstand:
                    f = (abstand - d) / d / 2
                    for p, v in ((q[i], 1), (q[j], -1)):
                        p[0] += dx * f * v
                        p[1] += dy * f * v
        q[-1] = list(fest)
        for p in q:
            p[0], p[1] = min(max(p[0], 55), W - 55), min(max(p[1], 55), H - 55)
    return [(round(x / W * 100, 2), round(y / H * 100, 2)) for x, y in q[:-1]]


def lagen(punkte):
    """Lage in Prozent: (Desktop, Handy)"""
    p = [punkt(*x) for x in punkte]
    return list(zip(entzerren(p, 74), entzerren(p, 118)))
