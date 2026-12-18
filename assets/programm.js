// Ergänzt die fertigen Seiten um Karte, Filter und Kalenderdateien. Ohne JavaScript bleibt alles lesbar.
(() => {
  const form = document.getElementById('filter');
  if (form) filtern(form);
  if (document.getElementById('punkte')) karte();
  document.querySelectorAll('article[data-termine]').forEach(speichern);

  function filtern(form) {
    const el = id => document.getElementById(id);
    const zeilen = [...document.querySelectorAll('.termin')];
    const norm = t => t.toLowerCase().replace(/\u00ad/g, '');
    const suchtext = new Map(zeilen.map(z => [z, norm(z.textContent)]));
    const j = new Date();
    const heute = [j.getFullYear(), j.getMonth() + 1, j.getDate()].map(n => String(n).padStart(2, '0')).join('-');
    const vorbei = z => { const d = z.dataset.bis || z.dataset.tag; return Boolean(d) && d < heute; };
    el('vorbei-feld').hidden = !zeilen.some(vorbei);

    const abschalten = (a, aus) => {
      a.classList.toggle('aus', aus);
      if (aus) { a.setAttribute('aria-disabled', 'true'); a.tabIndex = -1; }
      else { a.removeAttribute('aria-disabled'); a.removeAttribute('tabindex'); }
    };

    const anwenden = () => {
      const f = new FormData(form);
      const worte = norm(f.get('suche')).split(/\s+/).filter(Boolean);
      const ort = f.get('ort');
      const merkmale = ['familie', 'frei', 'ohne', 'voll'].filter(m => f.get(m));
      const tage = new Set();
      const treffer = new Set();
      zeilen.forEach(z => {
        const passt = worte.every(w => suchtext.get(z).includes(w)) && (!ort || z.dataset.ort === ort) &&
          merkmale.every(m => z.dataset[m] === '1') && (f.get('vorbei') || !vorbei(z));
        z.hidden = !passt;
        if (!passt) return;
        treffer.add(z.dataset.bis ? z.querySelector('a').href : z); // Ausstellungen nur einmal zählen
        if (z.dataset.tag) tage.add(z.dataset.tag);
      });
      document.querySelectorAll('.monat').forEach(m => {
        m.hidden = !m.querySelector('.termin:not([hidden])');
        abschalten(document.querySelector(`.jahr a[href="#${m.id}"]`), m.hidden);
      });
      document.querySelectorAll('.blatt a').forEach(a => abschalten(a, !tage.has(a.dataset.tag)));
      const aktiv = Boolean(worte.length || ort || merkmale.length);
      const n = treffer.size;
      el('stand').textContent = `${n} ${n === 1 ? 'Termin' : 'Termine'}${aktiv ? ' gefunden' : ''}`;
      el('leeren').hidden = !aktiv;
      el('keine').hidden = n > 0;
    };

    // Klick auf einen Kalendertag: zum ersten sichtbaren Termin dieses Tages
    document.querySelectorAll('.blatt a').forEach(a => a.addEventListener('click', e => {
      e.preventDefault();
      const z = zeilen.find(x => x.dataset.tag === a.dataset.tag && !x.hidden);
      if (!z) return;
      z.scrollIntoView({ block: 'center' });
      z.querySelector('a').focus({ preventScroll: true });
    }));
    form.addEventListener('input', anwenden);
    form.addEventListener('submit', e => e.preventDefault());
    form.addEventListener('reset', () => setTimeout(() => { anwenden(); el('suche').focus(); }));
    form.hidden = false;
    anwenden();
  }

  function karte() {
    const el = id => document.getElementById(id);
    const punkte = [...document.querySelectorAll('.punkt')];
    const tafel = el('tafel'), liste = el('ortsliste'), themen = el('themen');
    const zeilen = [...document.querySelectorAll('.termin')];
    let offen = null, thema = '';

    const schliessen = fokus => {
      if (!offen) return;
      const ziel = offen;
      offen.removeAttribute('aria-current');
      offen = null;
      tafel.hidden = true;
      liste.hidden = false;
      if (fokus) ziel.focus();
    };

    const oeffnen = a => {
      if (offen) offen.removeAttribute('aria-current');
      offen = a;
      a.setAttribute('aria-current', 'true');
      const li = a.parentElement;
      const ziele = a.dataset.ziele.split(' ');
      const passt = u => ziele.some(z => z.includes('#') ? u === `orte/${z.replace('#', '.html#')}` : u.split('#')[0] === `orte/${z}.html`);
      const heute = new Date().toLocaleDateString('sv-SE');
      const gesehen = new Set();
      const termine = zeilen.filter(z => {
        const u = z.querySelector('h3 a').getAttribute('href');
        if (!passt(u) || (z.dataset.bis || z.dataset.tag || '9') < heute) return false;
        if (z.dataset.bis) { if (gesehen.has(u)) return false; gesehen.add(u); } // Ausstellungen nur einmal
        return true;
      });
      tafel.className = `tafel ${li.classList[1]}`;
      tafel.innerHTML = `${a.querySelector('.motiv').outerHTML}<button type="button" class="zu">Schließen</button><h3 tabindex="-1"></h3>`;
      tafel.querySelector('h3').textContent = a.querySelector('span').textContent;
      if (termine.length) {
        const ul = document.createElement('ul');
        termine.slice(0, 4).forEach(z => {
          const l = document.createElement('li');
          const v = z.querySelector('h3 a').cloneNode(true);
          const d = document.createElement('span');
          d.textContent = z.querySelector('.datum .nurleser').textContent;
          l.append(d, v);
          ul.append(l);
        });
        tafel.append(ul);
      }
      const seiten = [...new Set(ziele.map(z => z.split('#')[0]))].filter(s => !ziele.some(z => z.startsWith(s + '#')));
      const fuss = document.createElement('p');
      fuss.className = 'mehr';
      seiten.forEach((s, i) => {
        const v = document.createElement('a');
        v.href = `orte/${s}.html`;
        v.textContent = seiten.length === 1 ? (termine.length > 4 ? `Alle ${termine.length} Termine` : 'Mehr erfahren')
          : a.dataset.namen.split('|')[i];
        if (seiten.length === 1) v.setAttribute('aria-label', `${v.textContent}: ${a.querySelector('span').textContent}`);
        fuss.append(v);
      });
      if (!li.classList.contains('station') && li.dataset.thema === 'festung') {
        const b = document.createElement('button');
        b.type = 'button';
        b.textContent = 'Alle Festungen auf der Karte zeigen';
        b.addEventListener('click', () => { waehlen('festung'); themen.querySelector('[data-thema=festung]').focus(); });
        fuss.prepend(b);
      }
      tafel.append(fuss);
      tafel.querySelector('.zu').addEventListener('click', () => schliessen(true));
      liste.hidden = true;
      tafel.hidden = false;
      tafel.querySelector('h3').focus({ preventScroll: true });
    };

    const waehlen = t => {
      thema = t;
      schliessen(false);
      themen.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.thema === t)));
      punkte.forEach(p => {
        const station = p.classList.contains('station');
        p.hidden = t === 'festung' ? !station : station || Boolean(t) && !p.dataset.thema.split(' ').includes(t);
      });
      const ul = document.createElement('ul');
      punkte.filter(p => !p.hidden).sort((a, b) => a.textContent.localeCompare(b.textContent, 'de')).forEach(p => {
        const a = p.querySelector('a');
        const li = document.createElement('li');
        const b = document.createElement('button');
        b.type = 'button';
        b.className = p.classList[1];
        b.innerHTML = a.innerHTML;
        b.addEventListener('click', () => { oeffnen(a); });
        b.addEventListener('mouseenter', () => p.classList.add('zeigen'));
        b.addEventListener('mouseleave', () => p.classList.remove('zeigen'));
        li.append(b);
        ul.append(li);
      });
      liste.replaceChildren(ul);
    };

    punkte.forEach(p => p.querySelector('a').addEventListener('click', e => {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return; // neuer Tab wie gewohnt
      e.preventDefault();
      oeffnen(e.currentTarget);
    }));
    themen.addEventListener('click', e => { const b = e.target.closest('button'); if (b) waehlen(b.dataset.thema); });
    el('karte').addEventListener('keydown', e => { if (e.key === 'Escape') schliessen(true); });
    themen.hidden = false;
    waehlen(thema);
  }

  function speichern(artikel) {
    const termine = artikel.dataset.termine.split('|').filter(Boolean);
    if (!termine.length) return;
    const titel = artikel.querySelector('h3').textContent;
    const uhr = z => z.split('-')[0].replace(/^0/, '').replace(':00', '') + ' Uhr';
    const box = document.createElement('div');
    box.className = 'speichern';
    if (termine.length > 1) box.innerHTML = '<p>In den Kalender übernehmen:</p>';
    termine.forEach(t => {
      const [tag, zeit = ''] = t.split(' ');
      const lang = new Date(tag + 'T12:00').toLocaleDateString('de-DE', { day: 'numeric', month: 'long' });
      const mehrfach = termine.filter(x => x.startsWith(tag)).length > 1;
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = termine.length === 1 ? 'In den Kalender übernehmen' : lang + (mehrfach ? `, ${uhr(zeit)}` : '');
      b.setAttribute('aria-label', `${b.textContent}${termine.length > 1 ? ' in den Kalender übernehmen' : ''}: ${titel}`);
      b.addEventListener('click', () => laden(titel, tag, zeit, artikel));
      box.append(b);
    });
    artikel.querySelector('.felder').after(box);
  }

  function laden(titel, tag, zeit, artikel) {
    const d = tag.replace(/-/g, '');
    const [von, bis] = zeit.split('-');
    const zeitpunkt = u => `TZID=Europe/Berlin:${d}T${u.replace(':', '')}00`;
    const esc = t => t.replace(/\\/g, '\\\\').replace(/([,;])/g, '\\$1');
    const falten = z => { // höchstens 75 Byte je Zeile
      const aus = [];
      let s = '', n = 0;
      for (const c of z) {
        const l = new TextEncoder().encode(c).length;
        if (n + l > 73) { aus.push(s); s = ' '; n = 1; }
        s += c; n += l;
      }
      return [...aus, s].join('\r\n');
    };
    const zeilen = [
      'BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Stadt Koeln//Veranstaltungsprogramm 2027//DE',
      'BEGIN:VTIMEZONE', 'TZID:Europe/Berlin',
      'BEGIN:STANDARD', 'DTSTART:19701025T030000', 'RRULE:FREQ=YEARLY;BYDAY=-1SU;BYMONTH=10', 'TZOFFSETFROM:+0200', 'TZOFFSETTO:+0100', 'END:STANDARD',
      'BEGIN:DAYLIGHT', 'DTSTART:19700329T020000', 'RRULE:FREQ=YEARLY;BYDAY=-1SU;BYMONTH=3', 'TZOFFSETFROM:+0100', 'TZOFFSETTO:+0200', 'END:DAYLIGHT',
      'END:VTIMEZONE',
      'BEGIN:VEVENT',
      `UID:${artikel.id}-${d}${von.replace(':', '')}@veranstaltungsprogramm-2027`,
      `DTSTAMP:${new Date().toISOString().replace(/[-:]|\.\d+/g, '')}`,
      von ? `DTSTART;${zeitpunkt(von)}` : `DTSTART;VALUE=DATE:${d}`,
      ...(bis ? [`DTEND;${zeitpunkt(bis)}`] : []),
      `SUMMARY:${esc(titel)}`, `LOCATION:${esc(artikel.dataset.treff)}`,
      'END:VEVENT', 'END:VCALENDAR',
    ];
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([zeilen.map(falten).join('\r\n') + '\r\n'], { type: 'text/calendar' }));
    a.download = `${artikel.id}-${tag}.ics`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }
})();
