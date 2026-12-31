from pathlib import Path
from html.parser import HTMLParser
from html import unescape,escape
import zipfile,re,json,hashlib
from urllib.parse import urlsplit
site=Path('site'); source=Path('site-overlays/career-v2-public-overlay.zip')
paths=['career/index.html']+[f'career/{i:02}.html' for i in range(12)]
class Parse(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True);self.links=[];self.images=[];self.ids=[];self.h1=[];self.in_h1=False;self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='a' and 'href' in a:self.links.append(a['href'])
        if tag=='img' and 'src' in a:self.images.append(a['src'])
        if 'id' in a:self.ids.append(a['id'])
        if tag=='h1':self.in_h1=True
    def handle_endtag(self,tag):
        if tag=='h1':self.in_h1=False
    def handle_data(self,data):
        if self.in_h1:self.h1.append(data)
with zipfile.ZipFile(source) as z:
    expected=set(paths+['homepage-section.html','assets/career-v2.css','assets/career-v2.js','asset-sha256.json'])
    assert set(z.namelist())==expected,'Unexpected package content'
    hashes=json.loads(z.read('asset-sha256.json'))
    for name,h in hashes.items():
        p=site/'assets'/name;assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==h,('Original asset mismatch',name)
    # Do not alter existing site assets or global search scripts.
    for name in ['assets/career-v2.css','assets/career-v2.js']:
        assert not (site/name).exists();(site/name).write_bytes(z.read(name))
    style='<link rel="stylesheet" href="/assets/career-v2.css">'
    script='<script defer src="/assets/career-v2.js"></script>'
    def metadata(s,main):
        title=' '.join(''.join(Parse(main).h1).split());assert title
        s,n=re.subn(r'<title>.*?</title>',lambda _: '<title>'+escape(title)+' | CandraMind</title>',s,count=1,flags=re.S|re.I);assert n==1
        # Update title only; leave canonical, analytics, existing sharing metadata and navigation intact.
        pat=r'<meta\b(?=[^>]*\bproperty=["\x27]og:title["\x27])[^>]*>'
        s=re.sub(pat,lambda _: '<meta property="og:title" content="'+escape(title,quote=True)+'">',s,count=1,flags=re.I)
        return s
    for name in paths:
        p=site/name;s=p.read_text(encoding='utf-8');main=z.read(name).decode('utf-8');assert '<main ' in main and main.endswith('</main>')
        revised,n=re.subn(r'<main\b[^>]*>.*?</main>',lambda _:main,s,count=1,flags=re.S);assert n==1,name
        # The original shell is byte-for-byte preserved, except explicit title/style/JS edits.
        assert revised.count('</head>')==1
        revised=metadata(revised,main).replace('</head>',style+(script if name=='career/index.html' else '')+'</head>',1)
        assert 'noindex' not in revised.lower(),name
        assert 'https://candramind.com/'+name in revised,name
        p.write_text(revised,encoding='utf-8')
    p=site/'index.html';s=p.read_text(encoding='utf-8');section=z.read('homepage-section.html').decode('utf-8')
    # Find the single existing section containing the career timeline. No other section is replaced.
    matches=[m for m in re.finditer(r'<section\b[^>]*>.*?</section>',s,re.S) if '<div class="timeline">' in m[0] and 'How I got here' in m[0]]
    assert len(matches)==1,'Homepage career section missing or ambiguous'
    m=matches[0];revised=s[:m.start()]+section+s[m.end():];assert revised.count('</head>')==1
    revised=revised.replace('</head>',style+'</head>',1);p.write_text(revised,encoding='utf-8')
    # Structural and confidentiality gates on the exact changed regions.
    order=lambda html:re.findall(r'<article\b[^>]*\bdata-chapter="(\d\d)"',html)
    assert order(z.read('career/index.html').decode())==['00']+[f'{i:02}' for i in range(11,0,-1)]
    assert order(section)==['00','11','10','02','01']
    total=0
    for name in paths+['index.html']:
        fragment=section if name=='index.html' else z.read(name).decode();parsed=Parse(fragment)
        assert len(parsed.ids)==len(set(parsed.ids)),name
        for src in parsed.images:
            resolved=(site/name).parent/src;assert resolved.is_file(),(name,src)
        for href in parsed.links:
            u=urlsplit(href)
            if u.scheme or u.netloc:continue
            if not u.path:
                if u.fragment:assert u.fragment in parsed.ids,(name,href)
                continue
            dest=(site/name).parent/u.path;assert dest.is_file(),(name,href)
        if name not in ('index.html','career/index.html'):
            a=re.search(r'<ul class="achievement-grid">(.*?)</ul>',fragment,re.S);assert a,name
            total+=len(re.findall(r'<li\b',a[1]));assert all(x in fragment for x in ('Key Achievements','Skills Applied','Skills Unlocked','Behind the Achievements','Selected Projects')),name
        assert not re.search(r'\b(?:500[,.]?000|half.million)\b',fragment,re.I),(name,'Unapproved target') if name in ('career/10.html','career/06.html') else True
    assert total==65,total
    print('Verified 13 Career pages, 65 achievements, approved homepage order, original image hashes and local links; only Career main regions and homepage highlights replaced.')
