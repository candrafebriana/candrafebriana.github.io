from pathlib import Path
import json, re, html, shutil
import xml.etree.ElementTree as ET
site = Path("site")
overlay = Path(__file__).resolve().parent
slug = "financial-inclusion-collective-business-personal-debt"
title = "Financial Inclusion: Collective Business, Personal Debt"
intro = "When agricultural cooperatives need capital, but their leaders are the ones putting personal assets at risk."
url = "https://candramind.com/" + slug + ".html"
image = "assets/financial-inclusion-clean-hero.webp"
tags = ["Agriculture", "Financial Inclusion", "Inclusive Finance"]
old_slug = "forgotten-middle-rice-economy"
old_title = "The Forgotten Middle of Indonesia’s Rice Economy"
old_intro = "Between better incomes for farmers and affordable rice for consumers, there is a business that we rarely talk about."
template = (site / (old_slug+".html")).read_text(encoding="utf-8")
body = (overlay / "financial-inclusion-article.html").read_text(encoding="utf-8")
prefix, tail = template.split('<article data-post="'+old_slug+'">', 1)
_, suffix = tail.split("</article>", 1)
prefix = prefix.replace(old_title,title).replace(html.escape(old_title),html.escape(title)).replace(old_intro,intro)
prefix = prefix.replace(old_slug+".html",slug+".html").replace("assets/rice-mill-hero.webp",image)
schema = {"@context":"https://schema.org","@type":"BlogPosting","author":{"@type":"Person","name":"Candra Dwi Febriana","url":"https://candramind.com/profile.html"},"headline":title,"description":intro,"image":"https://candramind.com/"+image,"datePublished":"2026-12-31","mainEntityOfPage":url,"inLanguage":"en-GB","keywords":tags}
prefix,count = re.subn(r'<script type="application/ld\+json">.*?</script>',lambda _: '<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False)+'</script>',prefix,count=1,flags=re.S)
assert count==1
suffix = suffix.replace('<a href="who-pays-for-sustainability.html">Who pays for sustainability?</a>','<a href="'+old_slug+'.html">'+old_title+'</a>',1)
page = prefix + body + suffix
assert page.count('data-post="'+slug+'"')==1
assert 'href="'+url+'"' in page
(site/(slug+".html")).write_text(page,encoding="utf-8")
for name in ("financial-inclusion-clean-hero.webp",):
    shutil.copyfile(overlay/"assets"/name,site/"assets"/name)
    assert (site/"assets"/name).stat().st_size < 200000
p=site/"articles.js"
raw=p.read_text(encoding="utf-8")
m=re.fullmatch(r'\s*const articles\s*=\s*(\[.*\]);?\s*',raw,re.S)
assert m,"Unexpected article index format"
items=[a for a in json.loads(m.group(1)) if a.get("id")!=slug]
items.insert(0,{"id":slug,"title":title,"intro":intro,"date":"31 December 2026 · 5 min read","tags":tags,"page":slug+".html","image":image})
p.write_text("const articles = "+json.dumps(items,ensure_ascii=False)+";\n",encoding="utf-8")
p=site/"blog.html"
s=p.read_text(encoding="utf-8")
link='<p><a href="'+slug+'.html">'+html.escape(title)+'</a></p>'
if link not in s:
    assert '<div id="posts">' in s
    s=s.replace('<div id="posts">','<div id="posts">'+link,1)
s,n=re.subn(r'articles\.js(?:\?v=[^"]*)?"','articles.js?v=20261231financialinclusion"',s,count=1)
assert n==1
p.write_text(s,encoding="utf-8")
p=site/"sitemap.xml"
s=p.read_text(encoding="utf-8")
if "<loc>"+url+"</loc>" not in s:
    s=s.replace("</urlset>","<url><loc>"+url+"</loc></url></urlset>",1)
ET.fromstring(s)
p.write_text(s,encoding="utf-8")
p=site/"feed.xml"
s=p.read_text(encoding="utf-8")
if "<guid>"+url+"</guid>" not in s:
    item="<item><title>"+html.escape(title)+"</title><description>"+html.escape(intro)+"</description><link>"+url+"</link><guid>"+url+"</guid><pubDate>Thu, 31 Dec 2026 00:00:00 +0700</pubDate></item>"
    assert "<item>" in s
    s=s.replace("<item>",item+"<item>",1)
ET.fromstring(s)
p.write_text(s,encoding="utf-8")
print("Financial inclusion article, blog index, sitemap, feed and editorial WebP image added.")