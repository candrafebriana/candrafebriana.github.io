from pathlib import Path
import re, shutil, zipfile, html
site=Path('site'); assets=site/'assets'
source=Path('site-overlays/career-academic-logos.webp')
data=source.read_bytes(); assert len(data)==36264 and data[:4]==b'RIFF' and data[8:12]==b'WEBP'
shutil.copyfile(source,assets/'career-academic-logos.webp')
with zipfile.ZipFile('site-overlays/selected-work-hero-assets.zip') as z:
    data=z.read('work-10-sgpp.webp'); assert data[:4]==b'RIFF' and data[8:12]==b'WEBP'
    (assets/'work-10-sgpp.webp').write_bytes(data)
items={'00':('career-academic-logos.webp','Universitas Padjadjaran and Universitas Trisakti emblems'), '03':('work-10-sgpp.webp','School of Government and Public Policy Indonesia logo')}
old='A Physicist with an Interest in Business'; new='A commercial leader, still a nerd at heart'
for p in site.rglob('*.html'):
    s=p.read_text(encoding='utf-8')
    if old in s: p.write_text(s.replace(old,new),encoding='utf-8')
css='<style id="cm-career-hero-style">.article-body>.cm-career-hero{margin:0 0 24px}.cm-career-hero img{display:block;width:100%;height:auto!important;max-height:340px!important;object-fit:contain!important;aspect-ratio:auto!important;background:#fff;border:1px solid var(--line,#ddd);border-radius:4px;box-sizing:border-box}.cm-career-card-media{margin:0 0 12px}.cm-career-card-media img{display:block;width:100%;height:120px;object-fit:contain;background:#fff;border-radius:4px;box-sizing:border-box}</style>'
for n,(name,alt) in items.items():
    p=site/'career'/f'{n}.html'; s=p.read_text(encoding='utf-8'); marker='<article class="article-body">'
    assert s.count(marker)==1,n
    assert 'cm-career-hero' not in s,n
    figure=f'<figure class="cm-career-hero"><img src="../assets/{name}" alt="{html.escape(alt,quote=True)}" fetchpriority="high" decoding="async"></figure>'
    s=s.replace(marker,marker+figure,1).replace('</head>',css+'</head>',1)
    p.write_text(s,encoding='utf-8')
p=site/'career/index.html'; s=p.read_text(encoding='utf-8')
pattern=r'<article\b[^>]*\bclass="[^"]*\bchapter\b[^"]*"[^>]*>.*?</article>'
found=list(re.finditer(pattern,s,re.S)); assert len(found)==12,len(found)
cardmap={}
for m in found:
    card=m[0]; ids=set(re.findall(r'href="(?:\.\./career/)?(\d{2})\.html"',card)); assert len(ids)==1,ids
    n=ids.pop(); assert n not in cardmap,n
    if n in items:
        name,alt=items[n]; figure=f'<figure class="cm-career-card-media"><img src="../assets/{name}" alt="{html.escape(alt,quote=True)}" loading="lazy" decoding="async"></figure>'
        card,count=re.subn(r'(</span>)(?=\s*<h3>)',lambda m:m[0]+figure,card,count=1); assert count==1,n
    cardmap[n]=card
assert set(cardmap)=={f'{i:02}' for i in range(12)}
for a,b in zip(found,found[1:]): assert not s[a.end():b.start()].strip(),'Unexpected content between career cards'
s=s[:found[0].start()]+'\n'.join(cardmap[n] for n in ['00']+sorted((n for n in cardmap if n!='00'),reverse=True))+s[found[-1].end():]
s=s.replace('</head>',css+'</head>',1)
p.write_text(s,encoding='utf-8')
assert [re.search(r'href="(?:\.\./career/)?(\d{2})\.html"',m[0])[1] for m in re.finditer(pattern,s,re.S)]==['00']+[f'{i:02}' for i in range(11,0,-1)]
assert new in (site/'career/00.html').read_text(encoding='utf-8')
print('Verified Career index academic foundations first, then newest-first (00, 11 to 01), original university and SGPP logos on two article heroes and matching cards.')
