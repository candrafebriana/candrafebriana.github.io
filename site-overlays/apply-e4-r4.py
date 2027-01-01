#!/usr/bin/env python3
"""Apply the approved E4/R4 overlay to the exact A5.5 production build; never deploys."""
from pathlib import Path
import argparse, hashlib, json, shutil, tempfile, zipfile
p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('output',type=Path);a=p.parse_args();here=Path(__file__).resolve().parent
m=json.loads((here/'E4-R4-change-manifest.json').read_text());digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected=dict(m['after'])
for k,v in m['changes'].items():
 if v['before'] is None:expected.pop(k)
 else:expected[k]=v['before']
actual={f.relative_to(a.baseline).as_posix():digest(f) for f in a.baseline.rglob('*') if f.is_file()}
if actual!=expected:
 mismatch=sorted(k for k in set(actual)|set(expected) if actual.get(k)!=expected.get(k));raise SystemExit('Baseline mismatch: '+', '.join(mismatch[:20])+'; rebase before applying.')
if a.output.exists():raise SystemExit('Output must not exist; use a new staging directory.')
with zipfile.ZipFile(here/'E4-R4-selective-overlay.zip') as z:
 if set(z.namelist())!=set(m['changes']):raise SystemExit('Overlay file set mismatch.')
 for k,v in m['changes'].items():
  if hashlib.sha256(z.read(k)).hexdigest()!=v['after']:raise SystemExit('Overlay checksum mismatch: '+k)
 shutil.copytree(a.baseline,a.output)
 for k in m['changes']:
  dest=a.output/k;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(k))
actual={f.relative_to(a.output).as_posix():digest(f) for f in a.output.rglob('*') if f.is_file()}
if actual!=m['after']:raise SystemExit('Candidate manifest mismatch.')
print(f"Validated {len(actual)} files; staging output: {a.output}. No deployment performed.")
