from pathlib import Path, PurePosixPath
import sys, json, zipfile, hashlib
root=Path(sys.argv[1]); zpath=Path(sys.argv[2]); m=json.loads(Path(sys.argv[3]).read_text()); a4=json.loads(Path(sys.argv[4]).read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
def inventory(): return {p.relative_to(root).as_posix():sha(p.read_bytes()) for p in root.rglob('*') if p.is_file()}
assert m['production_baseline']=='5ee362bdd8afc1176516d22ba087a472b7029de0'
assert len(a4['after'])==226 and inventory()==a4['after'],'A4 baseline mismatch'
assert len(m['after'])==248 and len(m['changes'])==132 and not m['deleted']
with zipfile.ZipFile(zpath) as z:
    names=z.namelist(); assert z.testzip() is None and len(names)==len(set(names)) and set(names)==set(m['changes'])
    for n in names:
        p=PurePosixPath(n); assert not p.is_absolute() and '..' not in p.parts and '.git' not in p.parts,n
        assert a4['after'].get(n)==m['changes'][n]['before'],n
        assert sha(z.read(n))==m['changes'][n]['after']==m['after'][n],n
    for n in names:
        p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
assert inventory()==m['after'],'A5 final file inventory mismatch'
print('A5 integrity PASS: 132 overlay files, 248 final SHA-256 checksums')
