from pathlib import Path
import functools,http.server,threading,sys
from playwright.sync_api import sync_playwright,expect
root=Path(sys.argv[1]).resolve();server=None
if len(sys.argv)>2:origin=sys.argv[2].rstrip('/')
else:
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
 threading.Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_port}'
slug='everything-everywhere-all-at-once-event-organiser.html'
with sync_playwright() as w:
 b=w.chromium.launch(headless=True, **({"executable_path":"/usr/bin/chromium"} if Path("/usr/bin/chromium").is_file() and not Path(w.chromium.executable_path).is_file() else {}));p=b.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 for pre in ('','id/'):
  for path in (pre+'index.html',pre+'blog.html',pre+slug):
   for width in (390,1440):
    p.set_viewport_size({'width':width,'height':900});res=p.goto(origin+'/'+path,wait_until='domcontentloaded');assert res and res.ok,path
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),(path,width)
    if path.endswith(slug):
     expect(p.locator('article h1')).to_contain_text('Everything Everywhere All at Once');expect(p.locator('article figure img')).to_have_count(2)
     assert p.locator('article').inner_text().find('COLLAGE_PLACEHOLDER')<0
     imgs=p.locator('article figure img');assert imgs.evaluate_all('async a=>{await Promise.all(a.map(x=>{x.loading="eager";return x.decode()}));return a.every(x=>x.naturalWidth>0)}')
     other='en' if pre else 'id'; assert p.locator(f'.cm-language a[data-locale="{other}"]').get_attribute('href')=='/'+('' if pre else 'id/')+slug
    else:expect(p.locator(f'a[href="/{pre}{slug}"]').first).to_be_visible()
    print('PASS',path,width,flush=True)
 assert not errors,errors;b.close()
if server:server.shutdown()
