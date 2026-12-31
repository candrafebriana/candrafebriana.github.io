from pathlib import Path
import json, re, html, shutil, zipfile
import xml.etree.ElementTree as ET
site = Path("site")
overlay = Path(__file__).resolve().parent
slug = "the-internet-belongs-to-cats"
title = "The Internet Belongs to Cats"
intro = "Two presentation awards, 754 billion views and what marketers can learn from a species that refuses to work."
url = "https://candramind.com/" + slug + ".html"
image = "assets/barbara-yawning.webp"
tags = ["Marketing", "Culture", "Personal Reflections", "Digital Media"]
old_slug = "2026-a-year-of-becoming"
old_title = "2026: A Year of Becoming"
old_intro = "A personal kaleidoscope of work, travels, curiosity and everything in between."
template = (site / (old_slug+".html")).read_text(encoding="utf-8")
body = (overlay / "internet-cats-article.html").read_text(encoding="utf-8")
prefix, tail = template.split('<article data-post="'+old_slug+'">', 1)
_, suffix = tail.split("</article>", 1)
prefix = prefix.replace(old_title,title).replace(html.escape(old_title),html.escape(title)).replace(old_intro,intro)
prefix = prefix.replace(old_slug+".html",slug+".html").replace("assets/2026-becoming-hero.webp",image)
schema = {"@context":"https://schema.org","@type":"BlogPosting","author":{"@type":"Person","name":"Candra Dwi Febriana","url":"https://candramind.com/profile.html"},"headline":title,"description":intro,"image":"https://candramind.com/"+image,"datePublished":"2026-12-31","mainEntityOfPage":url,"inLanguage":"en-GB","keywords":tags}
prefix,count = re.subn(r'<script type="application/ld\+json">.*?</script>',lambda _: '<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False)+'</script>',prefix,count=1,flags=re.S)
assert count==1
suffix = suffix.replace('<a href="who-pays-for-sustainability.html">Who pays for sustainability?</a>','<a href="'+old_slug+'.html">'+old_title+'</a>',1)
page = prefix + body + suffix
assert page.count('data-post="'+slug+'"')==1
assert 'href="'+url+'"' in page
(site/(slug+".html")).write_text(page,encoding="utf-8")
asset_names = {"barbara-yawning.webp", "barbara-portrait.webp", "barbara-and-candra.webp"}
with zipfile.ZipFile(overlay/"assets"/"internet-cats-assets.zip") as bundle:
    assert set(bundle.namelist()) == asset_names
    for name in asset_names:
        data = bundle.read(name)
        assert data[:4] == b"RIFF" and data[8:12] == b"WEBP" and len(data) < 600000, name
        (site/"assets"/name).write_bytes(data)
assert len(re.findall(r'<figure\b', body)) == 3
assert len(re.findall(r'<h2>', body)) == 6
assert all((site/"assets"/name).is_file() for name in asset_names)
p=site/"articles.js"
raw=p.read_text(encoding="utf-8")
m=re.fullmatch(r'\s*const articles\s*=\s*(\[.*\]);?\s*',raw,re.S)
assert m,"Unexpected article index format"
items=[a for a in json.loads(m.group(1)) if a.get("id")!=slug]
items.insert(0,{"id":slug,"title":title,"intro":intro,"date":"31 December 2026 · 4 min read","tags":tags,"page":slug+".html","image":image})
p.write_text("const articles = "+json.dumps(items,ensure_ascii=False)+";\n",encoding="utf-8")
p=site/"blog.html"
s=p.read_text(encoding="utf-8")
link='<p><a href="'+slug+'.html">'+html.escape(title)+'</a></p>'
if link not in s:
    assert '<div id="posts">' in s
    s=s.replace('<div id="posts">','<div id="posts">'+link,1)
s,n=re.subn(r'articles\.js(?:\?v=[^"]*)?"','articles.js?v=20261231cats"',s,count=1)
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
print("Internet cats article, blog index, sitemap, RSS and three original photographs added.")