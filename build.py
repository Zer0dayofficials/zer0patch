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
def image(g, prefix, eager=False):
    url=prefix+g["_cover_file"] if g.get("_cover_file") else cover(g.get("cover"))
    loading='fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="{e(url)}" alt="" referrerpolicy="no-referrer" decoding="async" {loading}>' if url else ''
def art(g,prefix="./",eager=False):
    return f'<div class="art" style="--game:{shade(g)}"><b aria-hidden="true">Z<span>0</span></b>{image(g,prefix,eager)}</div>'
def summary(g):
    text=g.get('summary','')
    return {
        'Il port per PS5, con sblocco contenuti, statistiche, turbo e Bullet Bill per P1.':'Unlock content, max out Player 1’s kart, and keep the turbo and Bullet Bill going in the PS5 port.',
        'Patch per puntare a 60 FPS. Le prestazioni effettive dipendono dalla scena.':'A 60 FPS target patch. Actual performance depends on the scene.',
        'Pacchetto con opzioni di gioco e patch del frame rate.':'A set of gameplay cheats and a 60 FPS patch.',
        'Pacchetto di cheat per Black Flag Resynced, per la versione specifica indicata.':'Gameplay, naval combat and a Fidelity-mode 60 FPS target for the listed build.',
    }.get(text,text)

def mod_label(m):
    return {'60fps':'60 FPS target','max/Infinite Reales/items/Ressources after buy/use/Spend':'Max / Infinite Reales, Items & Resources'}.get(m['name'],m['name'])

def mod_detail(m):
    memo=m.get('description') or m.get('hint') or ''
    return {'patch 60 fps':'Targets 60 FPS in Fidelity mode.','Max/infinite/resouce.':'Maxes or preserves supported resources when buying, using or spending them.'}.get(memo,memo)

def shell(site, title, prefix, body, js=False, desc='Version-matched PS5 cheats and patches for offline play.'):
    name=e(site.get('name','Zer0patch'))
    x=link(site.get('x'),'X <span aria-hidden="true">↗︎</span>','nav-link')
    k=link(site.get('kofi'),'Support <span class="wide">on Ko-fi</span> <span aria-hidden="true">↗︎</span>','btn btn-compact')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(desc)}"><meta name="color-scheme" content="dark"><meta name="theme-color" content="#10120f"><meta name="referrer" content="no-referrer">
<title>{e(title)} · {name}</title><link rel="icon" type="image/svg+xml" href="{prefix}assets/icon.svg?v=4"><link rel="stylesheet" href="{prefix}assets/site.css?v=4">{f'<script src="{prefix}assets/site.js?v=4" defer></script>' if js else ''}</head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap top-inner">
<a class="brand" href="{prefix}index.html" aria-label="{name} home"><img src="{prefix}assets/icon.svg?v=4" width="38" height="38" alt=""><span>{name.upper()}<small>PS5 PATCH ARCHIVE</small></span></a>
<nav aria-label="Main navigation"><a class="nav-link nav-library" href="{prefix}index.html#catalogo">Library</a>{x}{k}</nav>
</div></header>
<main id="main" class="wrap">{body}</main>
<footer><div class="wrap footer"><div><strong>{name.upper()}</strong><p>Independent community archive. Offline patches only; no games, PKGs or executables.</p></div><div class="footer-actions">{x}{k}</div></div></footer></body></html>'''

def card(g,i):
    slug=e(g['slug']); title=e(g['title']); typ='multi' if len(mods(g))>1 else 'single'
    return f'''<li class="game" data-kind="{typ}" data-search="{e(' '.join([g['title'],g['id'],g['version'],g['platform'],*[mod_label(m) for m in mods(g)],*[m['name'] for m in mods(g)]]))}">
<a href="./giochi/{slug}/index.html" class="card" style="--game:{shade(g)}" aria-label="{title}, open game page">
<div class="card-cover">{art(g)}<div class="card-index">/ {i+1:02}</div><span class="cover-pill">{'PATCH PACK' if typ=='multi' else 'SINGLE PATCH'}</span><span class="go" aria-hidden="true">›</span></div>
<div class="card-content"><div class="meta"><span>{e(g['platform']).replace(' · Port',' · PORT')}</span><span>V{e(g['version'])}</span></div>
<h3>{title}</h3><p>{e(summary(g))}</p><div class="card-foot"><code>{e(g['id'])}</code><span>{len(mods(g))} {'option' if len(mods(g))==1 else 'options'}</span></div>
</div></a></li>'''

def spotlight(games):
    count=len(games)
    labels=[]
    for i,g in enumerate(games):
        url='./'+g["_cover_file"] if g.get("_cover_file") else cover(g.get("cover"))
        labels.append(f'''<button type="button" class="slot" data-feature-title="{e(g['title'])}" data-feature-id="{e(g['id'])}" data-feature-image="{e(url)}" data-feature-slug="{e(g['slug'])}" data-feature-accent="{shade(g)}" aria-pressed="{'true' if i==0 else 'false'}"><span class="slot-index">{i+1:02}</span><span class="slot-name">{e(g['title'])}</span><span class="slot-arrow" aria-hidden="true">›</span></button>''')
    return f'''<div class="carousel-bar" hidden>
      <div class="spotlight" aria-label="Featured game selector" hidden>{"".join(labels)}</div>
      <div class="carousel-controls" aria-label="Featured carousel controls">
        <button type="button" class="arrow" data-step="-1" aria-label="Previous featured game">‹</button>
        <span class="carousel-count" aria-live="polite"><b id="slide-current">01</b><span aria-hidden="true"> / </span>{count:02}</span>
        <button type="button" class="arrow" data-step="1" aria-label="Next featured game">›</button>
      </div></div>''' if count>1 else ''

def home(site, games):
    g=games[0]; title=e(g['title']); slug=e(g['slug'])
    return shell(site,'PS5 Cheat & Patch Library','./',f'''<section class="hero" id="featured" aria-labelledby="headline" style="--game:{shade(g)}">
<div class="hero-art">{art(g,eager=True)}</div><div class="hero-hatch" aria-hidden="true"></div>
<div class="herotop"><span class="tag"><i></i>OFFLINE PS5 PATCHES</span><span class="edition">FEATURED GAMES</span></div>
<div class="hero-copy"><h1 id="headline">Play it<br><em>your way.</em></h1>
<p>Find cheats and performance patches for your exact PS5 build.</p><div class="hero-actions"><a class="btn" href="#catalogo">Explore library <span aria-hidden="true">↓</span></a></div></div>
<a class="feature-link" href="./giochi/{slug}/index.html"><span class="eyebrow">FEATURED PATCH</span><strong id="feature-title">{title}</strong><span class="feature-bottom"><code id="feature-id">{e(g['id'])}</code><span class="feature-open">Open game <b aria-hidden="true">↗︎</b></span></span></a>
</section>
{spotlight(games[:4])}
<div class="stats"><span><strong>{len(games):02}</strong> GAMES INDEXED</span><span><strong>{sum(len(mods(a)) for a in games):02}</strong> PATCH OPTIONS</span><span><strong>PS5</strong> OFFLINE ONLY</span></div>
<section class="catalog" id="catalogo"><div class="section-top"><div><div class="eyebrow">BROWSE THE CATALOG</div><h2>Explore the patch library<span>.</span></h2></div>
<div class="search-wrap"><label class="search" for="query"><span aria-hidden="true">⌕</span><span class="sr">Search the catalog</span><input id="query" type="search" placeholder="Search title, PPSA or cheat…" autocomplete="off"><kbd aria-hidden="true">/</kbd></label><button class="clear" id="clear" type="button" aria-label="Clear search" hidden>×</button></div></div>
<div class="filters" aria-label="Filter games"><button type="button" aria-pressed="true" data-filter="all">All games</button><button type="button" aria-pressed="false" data-filter="multi">Patch packs</button><button type="button" aria-pressed="false" data-filter="single">Single patches</button><span id="results" role="status">{len(games)} games</span></div>
<ul class="grid">{''.join(card(g,i) for i,g in enumerate(games))}</ul><div class="empty" id="empty" hidden><strong>No games found.</strong><p>Try a different title, title ID or cheat name.</p><button class="btn btn-compact" id="reset" type="button">Reset filters</button></div></section>''',True)

def game_page(site,g):
    title=e(g['title']); game_id=e(g['id']); ver=e(g['version']); file=f'{game_id}_{ver}.json'
    options=[]
    for i,m in enumerate(mods(g),1):
        memo=mod_detail(m)
        options.append(f'<li><span class="ordinal">{i:02}</span><div><h3>{e(mod_label(m))}</h3>{f"<p>{e(memo)}</p>" if memo else ""}</div></li>')
    credits=g['patch'].get('credits') or []
    if not isinstance(credits,list): credits=[credits]
    src=link(g.get('source'),'Artwork source ↗︎','source')
    return shell(site,g['title'],'../../',f'''<nav class="crumb" aria-label="Breadcrumb"><a href="../../index.html#catalogo">← Library</a><span aria-hidden="true">/</span><code>{game_id}</code></nav>
<section class="gamehero" style="--game:{shade(g)}"><div class="detail-cover">{art(g,"../../",eager=True)}{src}</div><div class="gamehead"><div class="eyebrow">PATCH FILE / {e(g['platform']).upper()}</div>
<h1>{title}</h1><p>{e(summary(g))}</p><dl class="spec"><div><dt>Title ID</dt><dd><code>{game_id}</code></dd></div><div><dt>Game version</dt><dd>{ver}</dd></div><div><dt>Patch options</dt><dd>{len(mods(g))}</dd></div></dl>
<a class="btn download" download="{file}" href="./{file}">Download JSON <span aria-hidden="true">↓</span></a></div></section>
<div class="notice"><strong>Match your build.</strong> Check the title ID and version before using the file. Offline play only, on a game you own. Results may vary by setup.</div>
<section class="options"><div class="eyebrow">WHAT’S INSIDE</div><h2>Included patches<span>.</span></h2><ol>{''.join(options)}</ol><p class="credit">Credits: {e(' · '.join(map(str,credits)) or 'zer0day')}</p></section>''',desc=summary(g))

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
    print(f'Build complete: {len(games)} pages, {sum(len(mods(g)) for g in games)} patch options.')
if __name__=='__main__': main()
