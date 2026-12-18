#!/usr/bin/env python3
"""Baut die Bildübersicht für Anna: index.html, Vorschaubilder, ZIP je Projekt.
Aufruf: python3 _seite/bau.py   (aus ~/github-umzug/anna-bilder)"""
import json, os, subprocess, zipfile, html
from pathlib import Path

W = Path(__file__).resolve().parent.parent
FREI = 'Darf gepostet werden.'
PROJEKTE = [
    dict(id='tasty-studios', name='Tasty Studios', zeile='Unsere Agentur-Seite', web='https://tastyrob123.github.io/tastystudios/', frei=FREI),
    dict(id='tide', name='TIDE', zeile='Beispielhotel von uns · Övelgönne, Hamburg', web='https://tastyrob123.github.io/tide/', frei=FREI),
    dict(id='kinilaw', name='KINILAW', zeile='Beispielrestaurant von uns · Siargao und Hamburg', web='https://tastyrob123.github.io/kinilaw/', frei=FREI + ' Nur das Logo ohne «by Tastyrob» verwenden.'),
    dict(id='ihr-haus', name='Ihr Haus', zeile='Beispielhaus von uns · Speicher am Sandtorkai, Hamburg', web='', frei=FREI),
    dict(id='maloja', name='Maloja', zeile='Beispielrestaurant von uns · Speicherstadt, Hamburg', web='', frei=FREI),
    dict(id='cat-and-gun', name='The Cat & Gun', zeile='Café und Bar · Catangnan, Siargao', web='https://tastyrob123.github.io/the-cat-and-gun/website/index.html', frei='', warten='Erst posten, wenn die Einverständniserklärung unterschrieben ist.'),
    dict(id='rudi-san', name='Rudi San', zeile='Private Chef und Eventkoch · rudisan.de', web='https://rudisan.de/', frei='', warten='Erst posten, wenn die Einverständniserklärung unterschrieben ist.'),
    dict(id='txtme', name='txtme.social', zeile='Kunde von uns · Amsterdam', web='https://txtme-social.sites.deploybase.eu/', frei='', warten='Erst posten, wenn Marouan zugestimmt hat.'),
]

def vorschau(quelle: Path, ziel: Path, breite: int):
    if ziel.exists() and ziel.stat().st_mtime >= quelle.stat().st_mtime:
        return
    ziel.parent.mkdir(parents=True, exist_ok=True)
    tmp = ziel.with_suffix('.tmp.jpg')
    subprocess.run(['sips', '-Z', str(breite), str(quelle), '--out', str(tmp)], capture_output=True, check=True)
    subprocess.run(['cwebp', '-quiet', '-q', '78', str(tmp), '-o', str(ziel)], capture_output=True, check=True)
    tmp.unlink(missing_ok=True)
    if not ziel.exists() or ziel.stat().st_size == 0:
        raise SystemExit(f'Vorschau fehlt: {ziel}')

def masse(p: Path):
    o = subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', str(p)], capture_output=True, text=True).stdout
    w = int(o.split('pixelWidth: ')[1].split()[0]); h = int(o.split('pixelHeight: ')[1].split()[0])
    return w, h

def kb(n):
    return f'{n/1e6:.0f} MB' if n > 1e6 else f'{n/1e3:.0f} KB'

gruppen_html = []
leiste = []
gesamt = 0
for pr in PROJEKTE:
    ordner = W / pr['id']
    if not (ordner / 'liste.json').exists():
        raise SystemExit(f'Projekt fehlt: {ordner}')
    liste = json.loads((ordner / 'liste.json').read_text())
    # eigene Fotos von The Cat & Gun dazu
    # ganz flache Streifen (schmale Leisten) weglassen
    def flach(d):
        w, h = masse(ordner / 'aufnahmen' / d)
        return h / w < 0.16
    fehlt = [d for d in liste['aufnahmen'] if not (ordner / 'aufnahmen' / d).exists()] + [d for d in liste['bilder'] if not (ordner / 'bilder' / d).exists()]
    if fehlt:
        raise SystemExit(f"{pr['id']}: Dateien fehlen: {fehlt[:5]}")
    liste['aufnahmen'] = [d for d in liste['aufnahmen'] if not flach(d)]
    eigene = sorted((W / '_cg-eigene').glob('*.jpg')) if pr['id'] == 'cat-and-gun' else []
    gruppen = [
        ('Website am Rechner', 'rechner', sorted((f for f in liste['aufnahmen'] if f.startswith('rechner')), key=lambda f: ('-start-' not in f, f)), 'aufnahmen', 3),
        ('Website am Handy', 'handy', sorted(f for f in liste['aufnahmen'] if f.startswith('handy')), 'aufnahmen', 6),
        ('Fotos der Website', 'foto', sorted(liste['bilder']), 'bilder', 4),
    ]
    if (ordner / 'werkzeuge').is_dir():
        gruppen.insert(2, ('Werkzeuge', 'rechner', sorted(f.name for f in (ordner / 'werkzeuge').glob('werkzeug-*.jpg')), 'werkzeuge', 3))
    if eigene:
        gruppen.append(('Eigene Fotos von The Cat & Gun', 'foto', [f.name for f in eigene], '../_cg-eigene', 4))
    # ZIP je Projekt
    zp = W / '_zip' / f"{pr['id']}.zip"
    zp.parent.mkdir(exist_ok=True)
    zt = zp.with_suffix('.tmp.zip')
    with zipfile.ZipFile(zt, 'w', zipfile.ZIP_STORED) as z:
        for titel, art, dateien, unter, _ in gruppen:
            for d in dateien:
                q = (ordner / unter / d).resolve()
                z.write(q, f"{pr['id']}/{titel}/{d}")
    zt.replace(zp)
    groesse = zp.stat().st_size
    anzahl = sum(len(g[2]) for g in gruppen)
    gesamt += anzahl
    hinweis = pr.get('warten')
    status = (f'<p class="st st--warten"><i></i>{html.escape(hinweis)}</p>' if hinweis
              else f'<p class="st st--frei"><i></i>{html.escape(pr["frei"])}</p>')
    web = f'<a class="knopf knopf--hell" href="{pr["web"]}" target="_blank" rel="noopener">Website ansehen<span>↗</span></a>' if pr['web'] else ''
    teile = [f'''<section class="pr" id="{pr['id']}">
<header class="pr__kopf platte">
  <div><h2>{html.escape(pr['name'])}</h2><p class="zeile">{html.escape(pr['zeile'])}</p>{status}</div>
  <div class="pr__knoepfe"><a class="knopf" href="https://github.com/Tastyrob123/anna-bilder/releases/download/bilder-2026-12-17/{pr['id']}.zip">Alle {anzahl} Bilder laden<span>↓</span></a>{web}<p class="mono">ZIP · {kb(groesse)}</p></div>
</header>''']
    for titel, art, dateien, unter, spalten in gruppen:
        if not dateien:
            continue
        kacheln = []
        for d in dateien:
            q = (ordner / unter / d).resolve()
            rel = os.path.relpath(q, W)
            v = W / '_vorschau' / (os.path.splitext(rel)[0].replace('/', '__') + '.webp')
            vorschau(q, v, 900 if art == 'rechner' else 700)
            an = W / '_ansicht' / (os.path.splitext(rel)[0].replace('/', '__') + '.webp')
            vorschau(q, an, 1800)
            w, h = masse(q)
            kacheln.append(f'<a class="k k--{art}" href="{rel}" data-w="{w}" data-h="{h}" data-name="{html.escape(d)}" data-ansicht="{os.path.relpath(an, W)}"><img src="{os.path.relpath(v, W)}" alt="" loading="lazy" decoding="async"></a>')
        teile.append(f'<div class="gr"><h3>{titel}<span class="mono">{len(dateien)}</span></h3><div class="raster raster--{art}" data-spalten="{spalten}">{"".join(kacheln)}</div></div>')
    teile.append('</section>')
    gruppen_html.append('\n'.join(teile))
    leiste.append(f'<a href="#{pr["id"]}">{html.escape(pr["name"])}</a>')

seite = (W / '_seite' / 'vorlage.html').read_text()
seite = seite.replace('{{LEISTE}}', ''.join(leiste)).replace('{{PROJEKTE}}', '\n'.join(gruppen_html)).replace('{{ANZAHL}}', str(gesamt)).replace('{{HAEUSER}}', str(len(leiste)))
(W / 'index.html').write_text(seite)
print('Bilder gesamt', gesamt)
