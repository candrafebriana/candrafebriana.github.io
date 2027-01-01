from pathlib import Path, PurePosixPath
import sys, json, zipfile, hashlib
root=Path(sys.argv[1]); zpath=Path(sys.argv[2]); m=json.loads(Path(sys.argv[3]).read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert m['baseline_commit']=='f466e8a313f77a0d843abb45295bc1e6c484c092'
assert len(m['after'])==226 and len(m['overlay'])==127
with zipfile.ZipFile(zpath) as z:
    assert z.testzip() is None
    names=z.namelist();assert len(names)==len(set(names)) and set(names)==set(m['overlay'])
    for n in names:
        p=PurePosixPath(n);assert not p.is_absolute() and '..' not in p.parts and '.git' not in p.parts,n
        assert sha(z.read(n))==m['overlay'][n]==m['after'][n],n
    for n in names:
        p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
actual={p.relative_to(root).as_posix():sha(p.read_bytes()) for p in root.rglob('*') if p.is_file()}
assert actual==m['after'],{'missing':sorted(set(m['after'])-set(actual)),'unexpected':sorted(set(actual)-set(m['after'])),'mismatch':sorted(k for k in set(actual)&set(m['after']) if actual[k]!=m['after'][k])}
print('A4 build integrity PASS: 127 overlay files, 226 final SHA-256 checksums')
