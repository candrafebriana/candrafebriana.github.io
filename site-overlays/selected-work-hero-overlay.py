from pathlib import Path
import html, re, zipfile
site=Path('site')
assets=site/'assets'
source=Path('site-overlays/selected-work-hero-assets.zip')
items={
'05':('A012.jpg','Agricultural field visit during my growth financing assignment','Agricultural field visit during my time at Koltiva.'),
'07':('work-07-warehouse.webp','Archival photograph inside a warehouse with workers and yellow pallets','Warehouse operations, from my Super Indo archive.'),
'08':('work-08-quality-education.webp','Original Jakarta Post supplement cover: In Pursuit of Quality Education','The Jakarta Post, In Pursuit of Quality Education, supplement edition, 4 October 2011.'),
'09':('work-09-embassy.webp','Candra in a suit at a diplomatic celebration','At a Thai diplomatic celebration in Jakarta, 2011.'),
'10':('work-10-sgpp.webp','School of Government and Public Policy Indonesia logo','School of Government and Public Policy (SGPP) Indonesia.'),
'11':('work-11-beyond-banking.webp','Conceptual mobile phone illustration with Beyond Banking on the screen','Edited conceptual illustration of Beyond Banking; not an original 2014 product screenshot.'),
'12':('work-12-reliance.webp','Reliance Syariah logo','Reliance Syariah.'),
'13':('work-13-ojk.webp','OJK and AFPI fintech licensing press conference reported by IDN Times','Photo: IDN Times / Vamela Aurina, 11 October 2019. Later licensing announcement, not a photograph of my 2018 work. <a href="https://www.idntimes.com/business/economy/6-fintech-ini-sudah-gol-izinnya-dari-ojk-00-1mvnn-48qq0l">Original report</a>.')}
with zipfile.ZipFile(source) as z:
    for n,(name,alt,caption) in items.items():
        if n!='05':
            data=z.read(name); assert data[:4]==b'RIFF' and data[8:12]==b'WEBP',name
            (assets/name).write_bytes(data)
        else: assert (assets/name).is_file(),name

def figure(n,card=False):
    name,alt,caption=items[n]; cls='cover' if card else 'article-cover'
    loading='loading="lazy"' if card else 'fetchpriority="high"'
    return f'<figure class="cm-restored-work-hero"><img src="../assets/{name}" alt="{html.escape(alt,quote=True)}" class="{cls}" {loading} decoding="async"><figcaption>{caption}</figcaption></figure>'
css='<style id="cm-restored-work-hero-style">.article-body>.cm-restored-work-hero{margin:0 0 24px}.article-body>.cm-restored-work-hero img{display:block;width:100%;height:auto!important;max-height:560px!important;object-fit:contain!important;aspect-ratio:auto!important;background:#f4f2eb;border-radius:4px}.article-body>.cm-restored-work-hero figcaption{font-size:13px;line-height:1.5;margin-top:8px;color:var(--muted,#536a5e)}</style>'
for n in items:
    p=site/'work'/f'{n}.html'; s=p.read_text(encoding='utf-8')
    marker='<article class="article-body">'; assert s.count(marker)==1,n
    a,b=s.split(marker,1)
    assert not re.match(r'\s*<figure',b),f'Unexpected existing hero {n}'
    s=a+marker+figure(n)+b
    assert s.count('</head>')==1
    s=s.replace('</head>',css+'</head>',1)
    p.write_text(s,encoding='utf-8')
p=site/'work/index.html';s=p.read_text(encoding='utf-8')
for n in items:
    cards=[m for m in re.finditer(r'<article\b[^>]*>.*?</article>',s,re.S) if f'href="../work/{n}.html"' in m[0]]
    assert len(cards)==1,n
    m=cards[0];new,count=re.subn(r'<div class="typographic">.*?</div>',lambda _:figure(n,True),m[0],count=1,flags=re.S)
    assert count==1,n
    s=s[:m.start()]+new+s[m.end():]
p.write_text(s,encoding='utf-8')
for n,(name,_,_) in items.items():
    assert (assets/name).is_file()
    assert f'../assets/{name}' in (site/'work'/f'{n}.html').read_text(encoding='utf-8')
    assert s.count(f'../assets/{name}')==1
assert len(re.findall(r'<article\b[^>]*\bclass="case"',s))==18
print('Verified 8 restored/added article heroes and matching archive cards; 18 case cards retained.')
