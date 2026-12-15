"""Generate the public catalog from one reviewed JSON file; Python stdlib only."""
import base64, html, json, os, re, shutil
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
def e(v): return html.escape(str(v),quote=True)
def web(v):
    if not isinstance(v,str) or not v or any(ord(c)<32 for c in v): return ''
    try:
        u=urlsplit(v); return v if u.scheme=='https' and u.hostname and not u.username and not u.password else ''
    except ValueError: return ''
def cover(v):
    return v if isinstance(v,str) and re.fullmatch(r'data:image/(?:jpeg|png|webp|gif);base64,[A-Za-z0-9+/=]+',v) else web(v)
def link(v, label, cls=''):
    return f'<a class="{cls}" href="{e(v)}" target="_blank" rel="noopener noreferrer">{label}</a>' if (v:=web(v)) else ''
def shade(g):
    a=g.get('accent',''); return a if re.fullmatch(r'#[0-9a-fA-F]{6}',str(a)) else '#a88bff'
def mods(g): return [m for m in g['patch']['mods'] if isinstance(m,dict) and m.get('name')]
def image(g, prefix):
    url=prefix+g["_cover_file"] if g.get("_cover_file") else cover(g.get("cover"))
    return f'<img src="{e(url)}" alt="" referrerpolicy="no-referrer" decoding="async">' if url else ''
def art(g,prefix="./"):
    return f'<div class="art" style="--game:{shade(g)}"><b aria-hidden="true">Z<span>0</span></b>{image(g,prefix)}</div>'
def shell(site, title, prefix, body, js=False, desc='Archivio di patch PS5 per il gioco offline.'):
    name=e(site.get('name','Zer0patch')); x=link(site.get('x'),'Segui su X','pill'); k=link(site.get('kofi'),'☕ Supporta su Ko-fi','pill support')
    return f'''<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(desc)}"><meta name="color-scheme" content="dark"><meta name="referrer" content="no-referrer">
<title>{e(title)} · {name}</title><link rel="icon" type="image/svg+xml" href="{prefix}assets/icon.svg"><link rel="stylesheet" href="{prefix}assets/site.css">{f'<script src="{prefix}assets/site.js" defer></script>' if js else ''}</head>
<body><a class="skip" href="#main">Salta al contenuto</a><header class="top"><div class="wrap top-inner">
<a class="brand" href="{prefix}index.html"><img src="{prefix}assets/icon.svg" width="36" height="36" alt="">{name}<span> / PS5</span></a>
<nav aria-label="Navigazione"><a class="pill nav-catalog" href="{prefix}index.html#catalogo">Catalogo</a>{x}{k}</nav>
</div></header><main id="main" class="wrap">{body}</main>
<footer><div class="wrap footer"><div><strong>{name}</strong><p>Patch della community per gioco offline. Nessun gioco, PKG o eseguibile distribuito.</p></div><div>{x}{k}</div></div></footer></body></html>'''
def card(g,i):
    slug=e(g['slug']); title=e(g['title']); typ='multi' if len(mods(g))>1 else 'single'
    return f'''<li class="game" data-kind="{typ}" data-search="{e(' '.join([g['title'],g['id'],g['version'],g['platform'],*[m['name'] for m in mods(g)]]))}">
<a href="./giochi/{slug}/index.html" class="card">{art(g)}<div class="card-content"><div class="meta"><span>{e(g['platform'])}</span><b>0{i+1} / PATCH</b></div>
<h3>{title}</h3><div class="codes"><code>{e(g['id'])}</code><span>v{e(g['version'])}</span></div>
<p>{e(g.get('summary',''))}</p><div class="card-foot"><span>{len(mods(g))} {'opzione' if len(mods(g))==1 else 'opzioni'}</span><span>Apri scheda ↗</span></div></div></a></li>'''
def home(site, games):
    g=games[0]
    return shell(site,'Archivio PS5','./',f'''<section class="hero" aria-labelledby="headline"><div class="hero-copy"><div class="eyebrow"><i></i> ARCHIVIO DI PATCH / PLAYSTATION 5</div>
<h1>Le tue regole.<br><em>La tua partita.</em></h1>
<p>Cheat e patch di zer0day per giocare offline. Trova il tuo gioco, controlla il codice e la versione, scarica il JSON.</p>
<a class="btn" href="#catalogo">Esplora il catalogo ↓</a></div>
<a class="hero-game" href="./giochi/{e(g['slug'])}/index.html" aria-label="{e(g['title'])}, apri scheda">{art(g)}<div><span class="eyebrow">IN EVIDENZA</span><strong>{e(g['title'])}</strong><code>{e(g['id'])}</code></div></a></section>
<div class="stats"><span><strong>{len(games):02}</strong> GIOCHI A CATALOGO</span><span><strong>{sum(len(mods(a)) for a in games):02}</strong> OPZIONI NEI FILE</span><span><strong>PS5</strong> SOLO OFFLINE</span></div>
<section class="catalog" id="catalogo"><div class="section-top"><div><div class="eyebrow">01 / ARCHIVIO</div><h2>Scegli il gioco.</h2></div>
<label class="search">⌕ <span class="sr">Cerca nel catalogo</span><input id="query" type="search" placeholder="Titolo, PPSA o cheat…" autocomplete="off"></label></div>
<div class="filters" aria-label="Filtra il catalogo"><button type="button" aria-pressed="true" data-filter="all">Tutti</button><button type="button" aria-pressed="false" data-filter="multi">Pacchetti cheat</button><button type="button" aria-pressed="false" data-filter="single">Patch singole</button><span id="results" role="status">{len(games)} giochi</span></div>
<ul class="grid">{''.join(card(g,i) for i,g in enumerate(games))}</ul><p class="empty" id="empty" hidden>Nessun gioco trovato. Prova con un altro titolo o codice PPSA.</p></section>''',True)
def game_page(site,g):
    title=e(g['title']); id=e(g['id']); ver=e(g['version']); file=f'{id}_{ver}.json'
    options=[]
    for i,m in enumerate(mods(g),1):
        memo=m.get('description') or m.get('hint') or ''
        options.append(f'<li><span class="ordinal">{i:02}</span><div><h3>{e(m["name"])}</h3>{f"<p>{e(memo)}</p>" if memo else ""}</div></li>')
    credits=g['patch'].get('credits') or []
    if not isinstance(credits,list): credits=[credits]
    src=link(g.get('source'),'Fonte della copertina ↗','source')
    return shell(site,g['title'],'../../',f'''<a href="../../index.html#catalogo" class="back">← Tutti i giochi</a>
<section class="gamehero" style="--game:{shade(g)}"><div>{art(g,"../../")}{src}</div><div class="gamehead"><div class="eyebrow">SCHEDA GIOCO / {e(g['platform'])}</div>
<h1>{title}</h1><div class="codes"><code>{id}</code><span>VERSIONE {ver}</span></div>
<p>{e(g.get('summary',''))}</p><a class="btn" download="{file}" href="./{file}">Scarica JSON ↓</a></div></section>
<div class="notice"><strong>Controlla la versione.</strong> Usa il file soltanto con l’ID e la versione indicati, su una copia che possiedi e in modalità offline. Le descrizioni sono quelle dei file: non garantiscono il funzionamento su ogni configurazione.</div>
<section class="options"><div class="eyebrow">02 / CONTENUTO DEL FILE</div><h2>Opzioni incluse.</h2><ol>{''.join(options)}</ol><p class="credit">Crediti: {e(' · '.join(map(str,credits)) or 'zer0day')}</p></section>''',desc=g.get('summary',''))
def main():
    c=json.loads((ROOT/'src/catalog.json').read_text(encoding='utf-8')); games=c['games']; site=c['site']
    if not games: raise ValueError('catalogo vuoto')
    seen=set()
    for g in games:
        slug=g['slug']; p=g['patch']
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug) or slug in seen: raise ValueError(f'Slug non valido o duplicato: {slug}')
        if not re.fullmatch(r'(?:PPSA|CUSA)\d{5}',g['id']) or not re.fullmatch(r'\d+(?:\.\d+){1,2}',g['version']): raise ValueError(f'ID/versione non validi: {slug}')
        if p.get('id')!=g['id'] or p.get('version')!=g['version'] or not isinstance(p.get('mods'),list): raise ValueError(f'Metadati JSON incoerenti: {slug}')
        seen.add(slug)
    target=ROOT/'dist'; tmp=ROOT/'.dist-build'
    if tmp.exists(): shutil.rmtree(tmp)
    tmp.mkdir(); shutil.copytree(ROOT/'assets',tmp/'assets')
    (tmp/'assets/covers').mkdir()
    for g in games:
        g.pop('_cover_file',None)
        value=cover(g.get('cover'))
        if value.startswith('data:'):
            prefix,data=value.split(',',1)
            fmt=prefix.split('/')[1].split(';')[0]
            filename=f'assets/covers/{g["slug"]}.{fmt}'
            (tmp/filename).write_bytes(base64.b64decode(data,validate=True))
            g['_cover_file']=filename
    (tmp/'.nojekyll').touch(); (tmp/'index.html').write_text(home(site,games),encoding='utf-8')
    for g in games:
        d=tmp/'giochi'/g['slug']; d.mkdir(parents=True)
        (d/'index.html').write_text(game_page(site,g),encoding='utf-8')
        (d/f'{g["id"]}_{g["version"]}.json').write_text(json.dumps(g['patch'],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if target.exists(): shutil.rmtree(target)
    os.replace(tmp,target)
    print(f'Build completata: {len(games)} schede, {sum(len(mods(g)) for g in games)} opzioni.')
if __name__=='__main__': main()
