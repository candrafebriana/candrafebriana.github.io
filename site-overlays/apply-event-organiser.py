#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys,zipfile,xml.etree.ElementTree as ET
root=Path(sys.argv[1]);here=Path(__file__).resolve().parent
m=json.loads((here/'event-organiser-manifest.json').read_text());expected=dict(m['after'])
for p,v in m['changes'].items():
 if v['before'] is None:expected.pop(p)
 else:expected[p]=v['before']
def inventory():return {f.relative_to(root).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in root.rglob('*') if f.is_file()}
assert inventory()==expected,'E4/R4 baseline changed; refusing to apply article overlay'
with zipfile.ZipFile(here/'event-organiser-overlay.zip') as z:
 assert set(z.namelist())==set(m['changes'])
 for p,v in m['changes'].items():assert hashlib.sha256(z.read(p)).hexdigest()==v['after'],p
 for p in m['changes']:
  d=root/p;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(z.read(p))
assert inventory()==m['after'],'final release checksums mismatch'
assert len(ET.parse(root/'sitemap.xml').getroot())==112
print('Event organiser overlay verified: 264 files, 112 sitemap URLs, 13 changed paths.')
