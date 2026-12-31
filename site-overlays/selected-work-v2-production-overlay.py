"""Install only the approved public Selected Work content into an already built site."""
from pathlib import Path
from html import escape,unescape
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import hashlib,json,re,zipfile
site=Path('site'); source=Path('site-overlays/selected-work-v2-public-overlay.zip')
works=['work/index.html']+[f'work/{i:02}.html' for i in range(1,19)]
careers=['career/index.html']+[f'career/{i:02}.html' for i in range(12)]
mainre=re.compile(r'<main\b[^>]*>.*?</main>',re.S|re.I)
style='<link rel="stylesheet" href="/assets/selected-work-v2.css">'
script='<script defer src="/assets/selected-work-v2.js"></script>'
class Parse(HTMLParser):
 def __init__(self,text):
  super().__init__(convert_charrefs=True);self.tags=[];self.words=[];self.h1=[];self.heading=False;self.skip=0;self.feed(text)
 def handle_starttag(self,tag,attrs):
  self.tags.append((tag,dict(attrs)))
  if tag=='h1':self.heading=True
  if tag in ('script','style','noscript'):self.skip+=1
 def handle_endtag(self,tag):
  if tag=='h1':self.heading=False
  if tag in ('script','style','noscript'):self.skip=max(0,self.skip-1)
 def handle_data(self,data):
  if not self.skip:self.words.append(data)
  if self.heading:self.h1.append(data)
def clean(s):return ' '.join(s.split())
def text(s):return clean(' '.join(Parse(s).words))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def replace_main(old,new):
 updated,n=mainre.subn(lambda _:new,old,count=1);assert n==1;return updated
def add_head(s,extra):
 assert s.count('</head>')==1 and 'selected-work-v2.css' not in s
 return s.replace('</head>',extra+'</head>',1)
def meta(s,attr,key,val):
 pat=r'<meta\b(?=[^>]*\b'+attr+r'=["\x27]'+re.escape(key)+r'["\x27])[^>]*>'
 tag='<meta '+attr+'="'+key+'" content="'+escape(val,quote=True)+'">'
 s,n=re.subn(pat,lambda _:tag,s,count=1,flags=re.I)
 return s if n else s.replace('</head>',tag+'</head>',1)
def section_insert(s,key,value,tree):
 attr='data-detail' if tree else 'id'
 pat=r'(<section\b(?=[^>]*\b'+attr+r'="'+re.escape(key)+r'")[^>]*>)(.*?)(</section>)'
 s,n=re.subn(pat,lambda m:m[1]+m[2]+value+m[3],s,count=1,flags=re.S);assert n==1,(key,tree);return s
changed=set(works+careers+['index.html','assets/selected-work-v2.css','assets/selected-work-v2.js','assets/site-search-index.json'])
before={str(p.relative_to(site)):digest(p) for p in site.rglob('*') if p.is_file() and str(p.relative_to(site)) not in changed}
with zipfile.ZipFile(source) as z:
 assert set(z.namelist())==set(works+['release.json','assets/selected-work-v2.css','assets/selected-work-v2.js'])
 d=json.loads(z.read('release.json'));assert len(d['hero'])==18
 for n,v in d['hero'].items():
  p=site/'assets'/v['file'];assert p.is_file() and digest(p)==v['sha256'],('Hero mismatch',n,v['file'])
 for n in ['assets/selected-work-v2.css','assets/selected-work-v2.js']:
  assert not (site/n).exists();(site/n).write_bytes(z.read(n))
 for n in works:
  p=site/n;old=p.read_text(encoding='utf-8');fragment=z.read(n).decode();assert fragment.startswith('<main ') and fragment.endswith('</main>')
  oldmain=mainre.search(old);assert oldmain,n
  assert clean(''.join(Parse(oldmain[0]).h1))==clean(''.join(Parse(fragment).h1)),('Title mismatch',n)
  if n in d['hero']:
   assert d['hero'][n]['file'] in oldmain[0],('Hero missing from original',n)
  new=replace_main(old,fragment)
  if n in d['metadata']:
   new=meta(new,'name','description',d['metadata'][n]['description']);new=meta(new,'property','og:description',d['metadata'][n]['description']);new=meta(new,'property','og:image','https://candramind.com/assets/'+d['hero'][n]['file'])
  new=add_head(new,style+(script if n=='work/index.html' else ''))
  p.write_text(new,encoding='utf-8')
 for n in careers:
  p=site/n;old=p.read_text(encoding='utf-8');s=old
  assert 'sw-proof' not in old,n
  for k,v in d['proofs'][n].items():s=section_insert(s,k,v,n=='career/index.html')
  # Exact core content preservation, apart from additive proof blocks and CSS.
  for v in d['proofs'][n].values():assert s.count(v)==1
  if d['proofs'][n]:
   reverse=s
   for v in d['proofs'][n].values():reverse=reverse.replace(v,'',1)
   assert reverse==old,n
   s=add_head(s,style)
  p.write_text(s,encoding='utf-8')
 p=site/'index.html';old=p.read_text(encoding='utf-8');s=old;seen=[]
 def home(m):
  a=m[0];keys=[k for k in d['cards'] if f'href="{k}"' in a]
  if not keys:return a
  assert len(keys)==1;key=keys[0];seen.append(key);v=d['cards'][key]
  pat=r'<span\b[^>]*\bclass="result"[^>]*>.*?</span>(\s*)<p\b[^>]*>.*?</p>'
  a,n=re.subn(pat,lambda x:v['result']+x[1]+v['description'],a,count=1,flags=re.S);assert n==1,key;return a
 s=re.sub(r'<article\b[^>]*\bclass="case"[^>]*>.*?</article>',home,s,flags=re.S)
 assert seen==list(d['cards']),seen
 assert re.search(r'<section\b[^>]*id="career-highlights"[^>]*>.*?</section>',old,re.S)[0] in s
 p.write_text(add_head(s,style),encoding='utf-8')
 # Reindex changed content without replacing the existing search engine or unrelated entries.
 p=site/'assets/site-search-index.json';index=json.loads(p.read_text(encoding='utf-8'));oldindex={row['url']:dict(row) for row in index};rows={row['url']:row for row in index}
 for n in works+careers+['index.html']:
  url='/' if n=='index.html' else '/'+n;assert url in rows,n
  s=(site/n).read_text(encoding='utf-8');m=mainre.search(s);assert m,n
  row=rows[url];title=clean(''.join(Parse(m[0]).h1));assert title==row['title'],(url,title,row['title'])
  row['text']=text(m[0])[:90000]
  if n in d['metadata']:row['description']=d['metadata'][n]['description']
  assert row['category']==oldindex[url]['category']
 p.write_text(json.dumps(index,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 # Structural, path, scope and confidentiality gates on all changed main regions.
 outcomes=skills=0
 for n in works+careers+['index.html']:
  s=(site/n).read_text(encoding='utf-8');m=mainre.search(s);assert m,n;f=m[0];parsed=Parse(f)
  assert 'noindex' not in s.lower(),n
  ids=[a['id'] for t,a in parsed.tags if 'id' in a];assert len(ids)==len(set(ids)),n
  for t,a in parsed.tags:
   if t=='img' and n in works:
    assert (site/n).parent.joinpath(a['src']).is_file(),(n,a['src'])
   if t!='a' or 'href' not in a or n not in works:continue
   u=urlsplit(a['href'])
   if u.scheme or u.netloc:continue
   if not u.path:
    assert not u.fragment or u.fragment in ids,(n,a['href']);continue
   dst=(site/n).parent.joinpath(unquote(u.path));assert dst.is_file(),(n,a['href'])
  if n in d['hero']:
   assert f'https://candramind.com/{n}' in s,n
   assert all(k in f for k in ['Key Outcomes','The Challenge','My Mandate','Skills Deployed','Execution Strategy','Lessons Unlocked','Behind the Project','Evidence &amp; References','Related Career Chapters']),n
   o=re.search(r'<ul\b[^>]*class="sw-outcomes"[^>]*>(.*?)</ul>',f,re.S);assert o,n;outcomes+=len(re.findall(r'<li\b',o[1]))
   skills+=len(re.findall(r'<li\b', ''.join(re.findall(r'<div\b[^>]*class="sw-skill-panel[^>]*>.*?</div>',f,re.S))))
   assert 'internal_review_only' not in f,n
   txt=text(f)
   if n=='work/02.html':assert not re.search(r'US\$\s*1\s*(?:M\b|million)',txt,re.I),n
   if n=='work/05.html':assert not re.search(r'\b500[,.]?000\b|half.million',txt,re.I),n
   if n=='work/06.html':assert not re.search(r'\b(?:KTPL|APPOLI|APOB|Amarta|300\s*million|300M)\b',txt,re.I),n
   if n=='work/17.html':assert '30+ new lenders' in txt and '15%' not in txt,n
 assert outcomes==58,outcomes
 assert skills==100,skills
 a=(site/'work/index.html').read_text(encoding='utf-8');assert re.findall(r'data-case="(\d\d)"',a)==[f'{i:02}' for i in range(1,19)]
 assert len([t for t,v in Parse(a).tags if t=='button' and 'data-work-path' in v])==5
 assert len(index)==len(oldindex)
 assert all(rows[k]==v for k,v in oldindex.items() if k not in {'/' if n=='index.html' else '/'+n for n in works+careers+['index.html']})
 after={str(p.relative_to(site)):digest(p) for p in site.rglob('*') if p.is_file() and str(p.relative_to(site)) not in changed}
 assert after==before, 'Unrelated files altered'
 print('Selected Work V2: 18 cases, 58 outcomes, 100 skills, 18 original hero hashes, 5 pathways, 24 additive Career proof blocks, six homepage cards and refreshed search entries verified. All unrelated files unchanged.')
