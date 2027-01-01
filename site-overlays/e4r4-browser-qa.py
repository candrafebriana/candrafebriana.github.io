from pathlib import Path
import functools, http.server, threading, sys, json, hashlib, urllib.parse
from playwright.sync_api import sync_playwright, expect
root=Path(sys.argv[1]).resolve(); manifest=json.loads(Path(sys.argv[2]).read_text())['after']
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin=sys.argv[3].rstrip('/') if len(sys.argv)>3 else f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as pw:
    browser=pw.chromium.launch(); ctx=browser.new_context(accept_downloads=True, viewport={'width':1440,'height':900})
    # Never send email, comments or analytics to external services. Real HTTP for site resources.
    def route(r):
        u=urllib.parse.urlsplit(r.request.url)
        if r.request.method not in ('GET','HEAD') or u.hostname!=urllib.parse.urlsplit(origin).hostname: r.abort()
        else:r.continue_()
    ctx.route('**/*',route); p=ctx.new_page();p.set_default_timeout(10000)
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    def go(path):
        res=p.goto(origin+'/'+path,wait_until='load',timeout=25000);assert res and res.ok,path
    def settled_layout(w):
        # Wait for the current document and its real rendered resources, not just the URL change.
        p.wait_for_load_state('load',timeout=25000)
        p.set_viewport_size({'width':w,'height':900})
        bad=p.evaluate("""async()=>{let a=[...document.images].filter(x=>x.getBoundingClientRect().width&&x.getAttribute('src'));await Promise.all(a.map(x=>{x.loading='eager';return x.decode().catch(()=>{})}));await document.fonts.ready;return a.filter(x=>!x.naturalWidth).map(x=>x.src)}""");assert not bad,bad
        result=p.evaluate("""async()=>{const frames=[];for(let i=0;i<3;i++){await new Promise(r=>requestAnimationFrame(r));frames.push({width:innerWidth,scroll:document.documentElement.scrollWidth})}const offenders=[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.right>innerWidth+1||r.left< -1)}).slice(0,20).map(e=>({tag:e.tagName,id:e.id,cls:String(e.className?.baseVal??e.className),left:Math.round(e.getBoundingClientRect().left),right:Math.round(e.getBoundingClientRect().right),scroll:e.scrollWidth,client:e.clientWidth}));return {frames,offenders}}""")
        assert all(f['scroll']<=f['width']+1 for f in result['frames']),(p.url,w,result)
        print('LAYOUT PASS',p.url,w,result['frames'],flush=True)
    def layout():
        for w in [320,375,768,1440]:settled_layout(w)
    for pre in ['','id/']:
        other='id' if not pre else 'en'; otherpre='id/' if not pre else ''
        go(pre+'career/00.html');expect(p.locator('.cm-r4-card')).to_have_count(2);layout()
        for slug in ['unpad-2009','trisakti-2013']:
            go(pre+'career/00.html');p.locator(f'.cm-r4-card[href="/{pre}research/{slug}.html"]').click();expect(p).to_have_url(origin+'/'+pre+'research/'+slug+'.html');layout()
            expect(p.locator('.cm-research h1')).to_be_visible()
            if slug=='unpad-2009':
                expect(p.locator('.cm-research svg')).to_be_visible();p.locator('.cm-research details summary').click();expect(p.locator('.cm-research details table')).to_be_visible();assert p.locator('.cm-research details tbody tr').count()>=16
            else:
                assert p.locator('.cm-research').inner_text().find('0.358')>=0 or '0,358' in p.locator('.cm-research').inner_text() or p.locator('.cm-research').inner_text().find('79')>=0
                # Verify a fresh narrow navigation as well as resize from desktop.
                p.set_viewport_size({'width':320,'height':900});go(pre+'research/'+slug+'.html');settled_layout(320)
                p.set_viewport_size({'width':1440,'height':900})
            p.locator(f'.cm-language a[data-locale="{other}"]').click();expect(p).to_have_url(origin+'/'+otherpre+'research/'+slug+'.html');p.locator('.cm-research-main .breadcrumb a').last.click();expect(p).to_have_url(origin+'/'+otherpre+'career/00.html#academic-research')
            go(pre+'career/00.html');p.locator('.cm-site-search button').click();p.locator('#cm-search-query').fill('CSAMT' if slug=='unpad-2009' else 'Kompas');a=p.locator(f'#cm-search-results a[href="/{pre}research/{slug}.html"]');expect(a).to_be_visible();a.click();expect(p).to_have_url(origin+'/'+pre+'research/'+slug+'.html')
            f=p.locator('.cm-request');expect(f).to_be_visible();assert not f.evaluate('(f)=>f.checkValidity()')
            for name,value in [('Name','QA Test'),('Institution','QA Institution'),('Email','qa@example.com'),('Purpose','QA only')]:f.locator(f'[name="{name}"]').fill(value)
            assert f.evaluate('(f)=>f.checkValidity()')
            # Headless Chrome has no mail client. Capture actual mailto navigation without sending.
            p.evaluate("localStorage.setItem('cdf-stats','off')");p.reload(wait_until='load');assert not p.evaluate('!!window.gtag')
            for name,value in [('Name','QA Test'),('Institution','QA Institution'),('Email','qa@example.com'),('Purpose','QA only')]:f.locator(f'[name="{name}"]').fill(value)
            session=ctx.new_cdp_session(p);session.send('Page.enable');nav=[];session.on('Page.frameRequestedNavigation',lambda e:nav.append(e.get('url','')))
            f.locator('button').click();p.wait_for_timeout(400)
            mail=[v for v in nav if v.startswith('mailto:')];assert mail,('mailto navigation not observed',slug)
            parsed=urllib.parse.urlsplit(mail[-1]);params=urllib.parse.parse_qs(parsed.query);assert parsed.path=='candra.dwifebriana@gmail.com' and 'QA only' in params['body'][0] and 'qa@example.com' in params['body'][0];assert not p.evaluate('!!window.gtag');session.detach()
            # Consent: existing loader creates gtag only on opt-in; external traffic blocked.
            p.get_by_role('button',name='Privasi & analytics' if pre else 'Privacy & analytics',exact=True).click();p.get_by_role('button',name='Izinkan analytics' if pre else 'Allow analytics',exact=True).click();assert p.evaluate("localStorage.getItem('cdf-stats')==='on' && !!window.gtag")
            p.evaluate("localStorage.setItem('cdf-stats','off')");print('PASS',pre+slug,flush=True)
        go(pre+'career/05.html');layout();expect(p.locator('#digital-engagement')).to_be_visible();p.locator('#digital-engagement a').click();expect(p).to_have_url(origin+'/'+pre+'work/21.html#digital-engagement');layout();assert '58' in p.locator('#digital-engagement').inner_text()
        print('PASS',pre+'E4 career and flagship',flush=True)
    for path in manifest:
        if path.endswith('.pdf'):
            r=ctx.request.get(origin+'/'+urllib.parse.quote(path,safe='/'));assert r.ok and hashlib.sha256(r.body()).hexdigest()==manifest[path],path
    assert not errors,errors
    browser.close()
server.shutdown();print('E4/R4 browser QA PASS: navigation, search, charts, form, consent, layout and PDF hashes',flush=True)
