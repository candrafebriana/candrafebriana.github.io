from pathlib import Path
import hashlib, json, sys, threading, functools, http.server, urllib.parse
from playwright.sync_api import sync_playwright, expect

root=Path(sys.argv[1]).resolve()
manifest=json.loads(Path(sys.argv[2]).read_text())['after']
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin=sys.argv[3].rstrip('/') if len(sys.argv)>3 else f'http://127.0.0.1:{server.server_port}'
results=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    ctx=browser.new_context(viewport={'width':390,'height':844},accept_downloads=True)
    # Never submit comments or send synthetic analytics events to production.
    def route(r):
        u=urllib.parse.urlsplit(r.request.url)
        if r.request.method not in ('GET','HEAD') or ('google-analytics.com' in u.netloc) or ('/collect' in u.path and u.netloc!='127.0.0.1'):
            r.abort()
        else: r.continue_()
    ctx.route('**/*',route)
    p=ctx.new_page();p.set_default_timeout(12000)
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    def go(path):
        errors.clear();r=p.goto(origin+'/'+path,wait_until='domcontentloaded',timeout=25000);assert r and r.ok,(path,r.status if r else None)
    def check(name,fn):
        try:
            p.set_viewport_size({'width':390,'height':844})
            errors.clear();fn();assert not errors,errors;results.append({'test':name,'pass':True});print('PASS',name,flush=True)
        except Exception as e:
            results.append({'test':name,'pass':False,'detail':str(e)[:1000]});print('FAIL',name,str(e)[:500],flush=True)
    def home(pre):
        go(pre+'index.html');expect(p.locator('.metrics strong').nth(2)).to_have_text('21');expect(p.locator('.metrics a')).to_have_attribute('href','/'+pre+'work/21.html');expect(p.locator('#featured article.case')).to_have_count(7)
        expect(p.locator('.hero img[src*="candramind-hero-collage-v2.webp"]')).to_have_count(1)
        expect(p.locator('.a5-achievement-pointers li')).to_have_count(15)
        assert p.locator('#career-highlights').bounding_box()['y'] < p.locator('#featured').bounding_box()['y'] < p.locator('#latest-writing').bounding_box()['y']
        expect(p.locator('html')).to_have_attribute('lang','id' if pre else 'en-GB')
        p.locator('.cm-site-search button').click();p.locator('#cm-search-query').fill('Di Balik 150+ Event' if pre else '150+ Events')
        a=p.locator('#cm-search-results a[href="/'+pre+'work/21.html"]');expect(a).to_be_visible();a.click();expect(p).to_have_url(origin+'/'+pre+'work/21.html')
    def stories(pre):
        go(pre+'work/21.html');expect(p.locator('h1')).to_have_text('Lebih dari Sekadar Event' if pre else 'Beyond the Event');expect(p.locator('.cm-flow-v21 li')).to_have_count(8);expect(p.locator('#evidence ol li')).to_have_count(5)
        p.locator('details.a3-case-nav summary').click();p.locator('.sw-quick a[href="#s7"]').click();expect(p).to_have_url(origin+'/'+pre+'work/21.html#s7');other='en' if pre else 'id';otherpre='' if pre else 'id/'
        p.locator('.cm-language a[data-locale="'+other+'"]').click();expect(p).to_have_url(origin+'/'+otherpre+'work/21.html#s7');expect(p.locator('#s7')).to_have_count(1)
        p.locator('.a3-menu').click();expect(p.locator('.a3-menu')).to_have_attribute('aria-expanded','true');p.keyboard.press('Escape');expect(p.locator('.a3-menu')).to_have_attribute('aria-expanded','false')
    def filt(pre):
        go(pre+'work/index.html');expect(p.locator('.sw-card:not([hidden])')).to_have_count(21);p.locator('details.a3-advanced').evaluate('(x)=>x.open=true');p.locator('[data-work-tier]').select_option('flagship');expect(p.locator('.sw-card:not([hidden])')).to_have_count(9);p.locator('[data-work-query]').fill('zzzznotfoundzzzz');expect(p.locator('.sw-card:not([hidden])')).to_have_count(0);p.locator('[data-work-reset]').click();expect(p.locator('.sw-card:not([hidden])')).to_have_count(21)
    def responsive(pre):
        for path in ['index.html','work/21.html','work/index.html','collaborate.html','cv.html','career/index.html','profile.html','blog.html']:
            go(pre+path)
            for width in [320,390,768,1160,1161,1440,1720,1920]:
                p.set_viewport_size({'width':width,'height':900});p.wait_for_timeout(80)
                assert p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),(pre+path,width,'horizontal overflow')
                broken=p.evaluate('''async()=>{let a=[...document.images].filter(x=>x.getBoundingClientRect().width&&x.getAttribute('src'));await Promise.all(a.map(x=>{x.loading='eager';return x.decode().catch(()=>{})}));return a.filter(x=>!x.naturalWidth).map(x=>x.src)}''');assert not broken,(path,broken)
            p.set_viewport_size({'width':390,'height':844})
            assert not errors,errors
    def links(pre):
        go(pre+'collaborate.html');expect(p.locator('.cm-service')).to_have_count(22);expect(p.locator('.cm-topic')).to_have_count(16);expect(p.locator('#evidence a[href="/'+pre+'work/21.html"]')).to_have_count(1);p.locator('#service-search').fill('PR');assert p.locator('.cm-service:not([hidden])').count()>0;p.locator('#search-clear').click();expect(p.locator('.cm-service:not([hidden])')).to_have_count(22);assert p.locator('#email-enquiry').get_attribute('href').startswith('mailto:')
        go(pre+'career/05.html');expect(p.locator('#projects .project-list a[href="/'+pre+'work/21.html"]')).to_have_count(1)
    def lightbox(pre):
        go(pre+'2026-a-year-of-becoming.html');op=p.locator('#cm-infographic-open');d=p.locator('#cm-infographic-dialog');op.click();expect(d).to_be_visible();p.keyboard.press('Escape');expect(d).not_to_be_visible();op.click();p.locator('#cm-infographic-close').click();expect(d).not_to_be_visible()
    def design(pre):
        go(pre+'work/index.html')
        expect(p.locator('.sw-card-media')).to_have_count(21)
        assert p.locator('.sw-card-media').evaluate_all("els=>els.every(e=>{let r=e.getBoundingClientRect();return r.width>0 && Math.abs(r.width/r.height-16/9)<0.04})"),'thumbnail ratio'
        go(pre+'cv.html');expect(p.locator('.a5-document')).to_have_count(3);expect(p.locator('.a5-doc-art img[src$=".svg"]')).to_have_count(3);expect(p.locator('a.a5-download[download]')).to_have_count(3);expect(p.locator('.a5-document-secondary a[download]')).to_have_count(3)
        for a in p.locator('.a5-document-secondary a[download]').all():
            path=urllib.parse.unquote(urllib.parse.urlsplit(a.evaluate('(x)=>x.href')).path.lstrip('/')); assert path in manifest,path
        d=p.locator('.a5-doc-preview').first;d.locator('summary').click();assert d.evaluate('(x)=>x.open')
        go(pre+'career/index.html');assert p.locator('.a5-explore-cta').count()>0
        assert p.locator('.a5-explore-cta').first.evaluate("x=>getComputedStyle(x).borderTopWidth!='0px'")
    def refinements(pre):
        go(pre+'index.html')
        h=p.locator('header a.a55-home-link');expect(h).to_have_count(1);expect(h).to_have_attribute('href','/'+pre+'index.html')
        expect(p.locator('#featured a[href="/'+pre+'work/13.html"]').first).to_have_count(1)
        a=p.locator('.contact-band .links>a');expect(a).to_have_count(5)
        # Check actual computed colour contrast including icon stroke in normal state.
        ratios=a.evaluate_all("""els=>{let rgb=s=>s.match(/[\\d.]+/g).slice(0,3).map(Number),lum=c=>rgb(c).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4}).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0),ratio=(a,b)=>(Math.max(a,b)+.05)/(Math.min(a,b)+.05);return els.map(e=>{let s=getComputedStyle(e),b=lum(s.backgroundColor);return [ratio(lum(s.color),b),...Array.from(e.querySelectorAll('svg path')).map(x=>ratio(lum(getComputedStyle(x).stroke),b))]})}""")
        assert all(row[0]>=4.5 and all(v>=3 for v in row[1:]) for row in ratios),ratios
        go(pre+'profile.html');expect(p.locator('main')).to_contain_text('IELTS Academic');expect(p.locator('main')).to_contain_text('Certified Blended BDS Coach');expect(p.locator('main')).to_contain_text('Barbara')
        p.set_viewport_size({'width':1440,'height':900});assert p.locator('.pf-capabilities article>*+*').first.evaluate("x=>parseFloat(getComputedStyle(x).borderLeftWidth)>=1")
        p.set_viewport_size({'width':390,'height':844})
        go(pre+'career/index.html');p.locator('details.a3-tree-disclosure').evaluate('(x)=>x.open=true');expect(p.locator('#tree-heading')).to_be_visible();assert p.evaluate("window.CM_CAPABILITY_DATA.nodes.length===121 && window.CM_CAPABILITY_DATA.clusters.length===27");p.locator('#cap-search-input').fill('Mathematical reasoning');p.locator('#cap-search-results button[data-cap-select="CAP-001"]').click();expect(p.locator('#cap-inspector h3')).to_have_text('Mathematical reasoning')
        for i in range(12):
            go(pre+f'career/{i:02d}.html');expect(p.locator('#role-scope')).to_have_count(1);assert p.locator('#role-scope li').count()>=2
            if i==4:
                expect(p.locator('main')).to_contain_text('Agustus 2014' if pre else 'August 2014');expect(p.locator('main')).to_contain_text('Februari 2015' if pre else 'February 2015')
        go(pre+'work/21.html');img=p.locator('img[src*="work-21-jkt48-pocari.webp"]');expect(img).to_have_count(1);assert 'JKT48' in img.get_attribute('alt')
        go(pre+'cv.html');expect(p.locator('.a55-references')).to_contain_text('tersedia atas permintaan' if pre else 'available upon request')
    def role_anchors(pre):
        roles={0:['physics-laboratory-assistant'],1:['management-trainee','warehouse-supervisor','assistant-manager-operations'],5:['commercial-development','project-delivery'],9:['pr-social-media','marketing-communications-research'],10:['marketing-pr','product-marketing','growth-financing']}
        other='en' if pre else 'id';otherpre='' if pre else 'id/'
        p.set_viewport_size({'width':1440,'height':900})
        for i in range(12):
            go(pre+f'career/{i:02d}.html')
            expect(p.locator('.chapter-recruiter-lead')).to_have_count(1)
            assert p.locator('.chapter-recruiter-lead').inner_text().strip()
        for i,ids in roles.items():
            path=f'career/{i:02d}.html'
            go(pre+path);expect(p.locator('.a55v3-mandate')).to_have_count(len(ids))
            for anchor in ids:
                # Test direct entry from LinkedIn, not just presence of an ID.
                p.goto('about:blank')
                go(pre+path+'#'+anchor);role=p.locator('#'+anchor)
                expect(role).to_have_count(1);expect(role.locator('h3')).to_be_visible()
                assert role.locator('ul li').count()>=2
                expect(role.locator('.a55v4-role-contact a')).to_have_attribute('href','/'+pre+'contact.html')
                assert p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                p.locator('.cm-language a[data-locale="'+other+'"]').click();expect(p).to_have_url(origin+'/'+otherpre+path+'#'+anchor);expect(p.locator('#'+anchor)).to_have_count(1)
                p.set_viewport_size({'width':390,'height':844});p.goto('about:blank');go(pre+path+'#'+anchor);expect(p.locator('#'+anchor+' h3')).to_be_visible();assert p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                p.set_viewport_size({'width':1440,'height':900})
        p.set_viewport_size({'width':390,'height':844})
    def pdfs():
        seen=set()
        for pre in ['','id/']:
            go(pre+'cv.html')
            for a in p.locator('a[download][href]').all():
                url=a.evaluate('(x)=>x.href');path=urllib.parse.unquote(urllib.parse.urlsplit(url).path.lstrip('/'))
                if not path.endswith('.pdf') or path in seen:continue
                assert path in manifest,path
                with p.expect_download(timeout=20000) as download:a.click()
                f=download.value.path();assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==manifest[path],path;seen.add(path)
        assert len(seen)==6,seen
    def analytics():
        go('index.html');p.evaluate("localStorage.removeItem('cdf-stats')");p.reload(wait_until='domcontentloaded');assert not p.evaluate('!!window.gtag')
        p.get_by_role('button',name='Decline',exact=True).click();assert p.evaluate("localStorage.getItem('cdf-stats')")=='off';assert not p.evaluate('!!window.gtag')
        p.get_by_role('button',name='Privacy & analytics',exact=True).click()
        with p.expect_response(lambda r:'www.googletagmanager.com/gtag/js?' in r.url,timeout=20000) as resp:p.get_by_role('button',name='Allow analytics',exact=True).click()
        assert resp.value.ok,resp.value.status;assert p.evaluate("localStorage.getItem('cdf-stats')")=='on';assert p.evaluate('!!window.gtag');p.evaluate("localStorage.setItem('cdf-stats','off')")
    def comments():
        go('the-internet-belongs-to-cats.html');expect(p.locator('#discussion')).to_be_visible();expect(p.locator('#commentform')).to_be_visible();p.wait_for_function("document.querySelector('#thread').textContent.trim().length>0",timeout=25000);t=p.locator('#thread').inner_text();assert 'Comments could not load' not in t,t
    for pre in ['','id/']:
        for name,fn in [('home/search',home),('flagship/anchor/menu',stories),('work filters',filt),('responsive/images',responsive),('collaboration/career',links),('lightbox',lightbox),('A5 visual components',design),('A5.5 refinement & career landing pages',refinements),('A5.5 V4 recruiter leads & role anchors',role_anchors)]:check((pre or 'en/')+name,lambda fn=fn,pre=pre:fn(pre))
    check('six actual PDF downloads and checksums',pdfs);check('analytics consent and tag loader (collection blocked)',analytics);check('comments read-only GET and UI',comments)
    browser.close()
server.shutdown()
print(json.dumps(results,ensure_ascii=False,indent=2));sys.exit(0 if all(x['pass'] for x in results) else 1)
