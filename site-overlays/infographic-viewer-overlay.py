from pathlib import Path
import re,hashlib
site=Path('site');p=site/'2026-a-year-of-becoming.html';asset=site/'assets/2026-becoming-infographic.webp'
assert asset.is_file()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
before={str(f.relative_to(site)):sha(f) for f in site.rglob('*') if f.is_file() and f!=p}
s=p.read_text(encoding='utf-8')
pattern=r'<a href="assets/2026-becoming-infographic\.webp" target="_blank" rel="noopener" aria-label="View full-size infographic">'
trigger='<a href="assets/2026-becoming-infographic.webp" id="cm-infographic-open" aria-label="View full-size infographic">'
s,n=re.subn(pattern,lambda _:trigger,s,count=1);assert n==1,'Expected original infographic link not found'
style='''<style id="cm-infographic-viewer-css">
#cm-infographic-open{cursor:zoom-in;display:block}#cm-infographic-open:focus-visible,#cm-infographic-dialog button:focus-visible{outline:3px solid #c4a060;outline-offset:4px}
#cm-infographic-dialog{box-sizing:border-box;width:min(96vw,1800px);max-width:96vw;max-height:92vh;max-height:92dvh;margin:auto;padding:0;border:1px solid #62786a;border-radius:8px;background:#172f28;color:#f6f4ef;overflow:auto;overscroll-behavior:contain;z-index:2147483647}
#cm-infographic-dialog:not([open]){display:none}#cm-infographic-dialog::backdrop{background:rgba(8,18,14,.88)}
#cm-infographic-dialog .cm-infographic-toolbar{position:sticky;top:0;z-index:2;display:flex;justify-content:space-between;align-items:center;gap:12px;padding:8px 14px;background:#172f28;color:#f6f4ef;border-bottom:1px solid #62786a;font:600 15px/1.4 system-ui,sans-serif}
#cm-infographic-close{display:inline-flex;justify-content:center;align-items:center;gap:8px;min-width:44px;min-height:44px;padding:6px 12px;border:1px solid #b6c6b5;border-radius:5px;background:#f6f4ef;color:#172f28;cursor:pointer;font:600 15px/1.3 system-ui,sans-serif;white-space:nowrap}
#cm-infographic-dialog .cm-infographic-image{display:block;width:100%;height:auto;max-height:none;max-width:none;object-fit:contain;margin:0;padding:0;border:0;cursor:default}
html.cm-infographic-open{overflow:hidden}
</style>'''
modal='''<dialog id="cm-infographic-dialog" aria-labelledby="cm-infographic-title"><div class="cm-infographic-toolbar"><span id="cm-infographic-title">2026: A Year of Becoming</span><button type="button" id="cm-infographic-close" autofocus><span aria-hidden="true">×</span> Close</button></div><img class="cm-infographic-image" alt="Illustrated timeline of the twelve months of 2026" decoding="async"></dialog>'''
script='''<script id="cm-infographic-viewer-js">(()=>{
const link=document.getElementById('cm-infographic-open'),dialog=document.getElementById('cm-infographic-dialog'),close=document.getElementById('cm-infographic-close');
if(!link||!dialog||!close||typeof dialog.showModal!=='function')return;
link.setAttribute('aria-haspopup','dialog');link.setAttribute('aria-controls',dialog.id);
link.addEventListener('click',e=>{if(e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||dialog.open)return;e.preventDefault();const img=dialog.querySelector('img');img.src=link.href;img.alt=link.querySelector('img').alt;dialog.showModal();document.documentElement.classList.add('cm-infographic-open');dialog.scrollTop=0;close.focus({preventScroll:true});});
close.addEventListener('click',()=>dialog.close());
dialog.addEventListener('cancel',e=>{e.preventDefault();dialog.close();});
let outside=false;const isOutside=e=>{const r=dialog.getBoundingClientRect();return e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom;};
dialog.addEventListener('pointerdown',e=>{outside=e.target===dialog&&isOutside(e);});
dialog.addEventListener('click',e=>{if(outside&&e.target===dialog&&isOutside(e))dialog.close();outside=false;});
dialog.addEventListener('close',()=>{document.documentElement.classList.remove('cm-infographic-open');link.focus({preventScroll:true});});
})();</script>'''
assert s.count('</head>')==1 and s.count('</body>')==1
assert 'cm-infographic-dialog' not in s
s=s.replace('</head>',style+'</head>',1).replace('</body>',modal+script+'</body>',1)
assert s.count('id="cm-infographic-dialog"')==1 and s.count('id="cm-infographic-open"')==1
p.write_text(s,encoding='utf-8')
assert before=={str(f.relative_to(site)):sha(f) for f in site.rglob('*') if f.is_file() and f!=p},'Unrelated files changed'
print('2026 infographic viewer installed: native modal, visible Close, Escape, backdrop close, focus restoration; all other files and original image unchanged.')
