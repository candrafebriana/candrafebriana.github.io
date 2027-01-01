from pathlib import Path, PurePosixPath
import sys, json, zipfile, hashlib
root=Path(sys.argv[1]); zpath=Path(sys.argv[2]); m=json.loads(Path(sys.argv[3]).read_text()); a5=json.loads(Path(sys.argv[4]).read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
def inventory(): return {p.relative_to(root).as_posix():sha(p.read_bytes()) for p in root.rglob('*') if p.is_file()}
assert m['production_baseline']=='c65c6a0c68ab6effb2898a4c6e2ddcfd6717d4cd'
assert len(a5['after'])==248 and inventory()==a5['after'],'A5 baseline mismatch'
assert len(m['after'])==250 and len(m['changes'])==112 and not m['deleted']
with zipfile.ZipFile(zpath) as z:
    names=z.namelist(); assert z.testzip() is None and len(names)==len(set(names)) and set(names)==set(m['changes'])
    for n in names:
        p=PurePosixPath(n); assert not p.is_absolute() and '..' not in p.parts and '.git' not in p.parts,n
        assert a5['after'].get(n)==m['changes'][n]['before'],n
        assert sha(z.read(n))==m['changes'][n]['after']==m['after'][n],n
    for n in names:
        p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
assert inventory()==m['after'],'A5.5 final file inventory mismatch'
print('A5.5 integrity PASS: 112 overlay files, 250 final SHA-256 checksums')
