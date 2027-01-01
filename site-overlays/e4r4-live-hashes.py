from pathlib import Path
import hashlib,json,urllib.request,urllib.parse,xml.etree.ElementTree as ET,sys,time
from concurrent.futures import ThreadPoolExecutor
m=json.loads(Path(sys.argv[1]).read_text())['after']; origin='https://candramind.com'
paths=[p for p in m if p.endswith(('.html','.pdf','.css','.js','.svg','.png','.webp','.jpg','.jpeg','.json')) and not p.endswith('404.html')]+[p for p in ['sitemap.xml','robots.txt','feed.xml'] if p in m]
def check(p):
    url=origin+'/'+urllib.parse.quote(p,safe='/'); last=None
    for i in range(3):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'CandraMind-A55-verification/1.0','Cache-Control':'no-cache'})
            with urllib.request.urlopen(req,timeout=25) as r:
                data=r.read(); assert r.status==200 and urllib.parse.urlsplit(r.url).hostname=='candramind.com'
            assert hashlib.sha256(data).hexdigest()==m[p],('hash mismatch',p)
            if p=='sitemap.xml': assert len(ET.fromstring(data).findall('{http://www.sitemaps.org/schemas/sitemap/0.9}url'))==112
            return p
        except Exception as e:
            last=e;time.sleep(3*(i+1))
    raise RuntimeError((p,str(last)))
with ThreadPoolExecutor(max_workers=6) as pool:
    for p in pool.map(check,paths): print('LIVE PASS',p,flush=True)
for p in ('/','/id/'):
    with urllib.request.urlopen(origin+p,timeout=25) as r: assert r.status==200 and hashlib.sha256(r.read()).hexdigest()==m[p.lstrip('/')+'index.html'],p
print('LIVE HASH PASS',len(paths),'files plus two directory routes')
