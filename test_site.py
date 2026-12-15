import base64, json, shutil, tempfile, subprocess, sys
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
R=Path(__file__).resolve().parent
class Doc(HTMLParser):
    def __init__(self): super().__init__(); self.local=[]
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('href','src') and v and not urlsplit(v).scheme and not v.startswith('#'):
                self.local.append(urlsplit(v).path)
def run(r,ok=True):
    done=subprocess.run([sys.executable,str(r/'build.py')],capture_output=True,text=True)
    assert (done.returncode==0)==ok,(done.stdout,done.stderr)
    return r/'dist'
def write(p,c):p.write_text(json.dumps(c,ensure_ascii=False),encoding='utf-8')
def inspect(d,c):
    assert not list(d.rglob('pannello.html'))
    assert not (d/'src').exists()
    for f in d.rglob('*.html'):
        page=f.read_text(encoding='utf-8')
        assert '<html lang="en">' in page
        parser=Doc(); parser.feed(page)
        assert len(parser.local)>1
        assert all((f.parent/k).exists() for k in parser.local), (f,parser.local)
    for g in c['games']:
        f=d/'giochi'/g['slug']/f'{g["id"]}_{g["version"]}.json'
        assert json.loads(f.read_text())==g['patch']
        assert f.with_name('index.html').exists()
        assert list((d/'assets/covers').glob(g['slug']+'.*'))
def main():
    c=json.loads((R/'src/catalog.json').read_text())
    inspect(run(R),c)
    with tempfile.TemporaryDirectory() as name:
        t=Path(name); shutil.copy(R/'build.py',t); shutil.copytree(R/'assets',t/'assets'); (t/'src').mkdir()
        f=t/'src/catalog.json'
        fake=json.loads(json.dumps(c['games'][0]))
        fake.update(slug='test-nuovo',title='<script>no</script>',id='PPSA99999')
        fake['patch']['id']='PPSA99999'
        c['games'].append(fake); write(f,c); d=run(t); inspect(d,c)
        new=(d/'giochi/test-nuovo/index.html').read_text()
        assert '&lt;script&gt;no&lt;/script&gt;' in new and '<script>no</script>' not in new
        fake['slug']='../segreto'; write(f,c); run(t,False)
        assert not (t/'segreto').exists()
        fake['slug']=c['games'][0]['slug']; write(f,c); run(t,False)
    print('OK: pagine, cover locali, download equivalenti, nuova scheda, escaping, slug invalidi/duplicati e pannello escluso.')
if __name__=='__main__': main()
