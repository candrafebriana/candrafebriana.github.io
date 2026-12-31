from pathlib import Path
from html import escape
from html.parser import HTMLParser
import hashlib, json, re, sys

site=Path(sys.argv[1]); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'collaborate.html':'244f435a849cb4df58c8a44e01b66f9dc3bfa2a3d1c36225de00c61fdd4b6bae','work/index.html':'a173d9b645bc7c6dc9d1546b9c3bae58a0dfefe890b049629fe7d3cfd709e7e1','assets/site-search-index.json':'b62f976cefc7f8348e3cbe250f32a312cf05f24e31d7250a69c7472ac48feabb'}
for name,h in expected.items(): assert sha(site/name)==h,('unexpected R1/R2 baseline',name)
p=site/'collaborate.html'; s=p.read_text(encoding='utf-8')
def swap(a,b):
 global s
 a,b=escape(a,quote=False),escape(b,quote=False)
 assert a in s,a
 s=s.replace(a,b)
for a,b in [
("I enjoy figuring out how things work, why they sometimes don't, and what we can do about it. If you're building a business, launching a product or developing a team, I can help turn a difficult question into something you can act on.","I like getting to the bottom of a problem. I can help you test a business idea, bring a product to market, train your team or take on a project that needs an extra pair of experienced hands."),
("Review your business model, identify constraints and prioritise opportunities. Leave with a diagnostic and a practical growth roadmap.","Review how your business makes money, where growth gets stuck and what to tackle first. We can turn the findings into a business plan."),
("Map potential partners, assess market and financing readiness, and develop a partnership proposition and action plan. I focus on business readiness, not investment recommendations or guaranteed funding.","Identify potential partners, prepare a partnership proposal and assess whether your enterprise is ready for buyer or lender discussions. Funding decisions remain with the lender."),
("Define the customer, positioning and value proposition; prepare launch and adoption priorities.","Identify the right customers, define why they should choose your product and prepare a launch and adoption plan."),
("Connect marketing to commercial goals: audience segments, channel mix, acquisition plan, campaign calendar and measures.","Choose your audiences, channels, acquisition goals and campaign calendar, with a way to measure what works."),
("Plan a launch or announcement, write press releases, map relevant media and prepare outreach, Q&A and spokesperson briefs. Editorial coverage is not guaranteed.","Plan a launch or announcement, write press releases, identify relevant journalists and prepare media outreach and spokesperson briefs."),
("I have trained cooperative managers, coached enterprises in Banyuwangi and spoken at universities. I hold an ATL–IFC blended BDS coaching credential.","I have trained cooperative managers, coached enterprises in Banyuwangi and spoken at universities."),
("Need an extra pair of experienced hands? I can take on a defined workstream, investigate a question, prepare a proposal or coordinate delivery alongside your team.","If your team is short of time or needs a particular skill, I can lead an agreed part of the project, from research and planning to delivery."),
("Build a campaign concept and activation plan, coordinate implementation and review results.","Turn an agreed marketing plan into a live campaign, coordinate delivery and review results."),
("Applied research & business analysis","Market research & business analysis"),
("Knowledge products & technical documentation","Reports, guides & learning materials"),
("Project-based specialist collaboration","Specialist project assignments"),
("Join a consulting, business or development team for a defined technical workstream, with agreed outputs and milestones.","Join your consulting or project team for a specific assignment, with agreed deadlines and deliverables."),
("My assignments include Prixa's JICA–Dream Incubator product–market fit research, Koltiva's Rubber Wiki and programme development at Rikolto. My May 2024 portfolio recorded an estimated 150+ events and campaigns across a range of roles.","I have contributed to Prixa's JICA–Dream Incubator research, worked on Koltiva's Rubber Wiki and supported programme development at Rikolto."),
("These are topics I can tailor to your audience. Choose a practical workshop, guest lecture or longer programme; not every topic has been delivered as a standalone course.","Choose from these proposed topics. I can tailor a workshop, guest lecture or longer programme to your audience."),
("For bD teams, programme staff.","For business development teams and programme staff."),
("For mSMEs, cooperative managers.","For MSMEs and cooperative managers."),
("I welcome defined assignments, longer collaborations and non-commercial knowledge exchange. We'll agree the scope, timing, fees where applicable and confidentiality before starting.","We can work on a one-off assignment or over a longer period. Before starting, we'll agree what needs doing, timing, fees where applicable and confidentiality."),
]:swap(a,b)
# Put product marketing with marketing. Keep stable service IDs and inquiry/deep-link behaviour.
m=re.search(r'<details class="cm-service" id="service-03">.*?</details>',s,re.S); assert m
item=m.group();s=s[:m.start()]+s[m.end():]
marker='<details class="cm-service" id="service-05">'; assert s.count(marker)==1
s=s.replace(marker,item+marker,1)
s=s.replace('aria-label="4 service groups" class="cm-services"','aria-label="3 service groups" class="cm-services"',1).replace('aria-label="5 service groups" class="cm-services"','aria-label="6 service groups" class="cm-services"',1)
# Visible sequence follows the new order; stable identifiers are deliberately unchanged.
s=s.replace('id="service-03"><summary><span class="cm-num">03</span>','id="service-03"><summary><span class="cm-num">04</span>',1).replace('id="service-04"><summary><span class="cm-num">04</span>','id="service-04"><summary><span class="cm-num">03</span>',1)
# The official Prixa announcement is already linked in the press box, so avoid an identical second link.
pat=r' · <a href="https://en\.prnasia\.com/[^\"]+">Prixa funding announcement — PR Newswire</a>'
s,n=re.subn(pat,'',s);assert n==1
assert s.count('class="cm-service"')==22 and s.count('class="cm-topic"')==16
p.write_text(s,encoding='utf-8')
p=site/'work/index.html'; w=p.read_text(encoding='utf-8')
for old in ('Commercial coordination milestone','Research &amp; recommendation milestone'):
 pattern='<p class="sw-kind">'+old+'</p>'; assert w.count(pattern)==1
 w=w.replace(pattern,'<p class="sw-kind">'+old+' · Conceptual illustration</p>',1)
p.write_text(w,encoding='utf-8')
class MainText(HTMLParser):
 def __init__(self,raw):
  super().__init__(convert_charrefs=True);self.active=0;self.skip=0;self.words=[];self.feed(raw)
 def handle_starttag(self,tag,attrs):
  if tag=='main':self.active+=1
  if tag in ('script','style','noscript'):self.skip+=1
 def handle_endtag(self,tag):
  if tag=='main':self.active=max(0,self.active-1)
  if tag in ('script','style','noscript'):self.skip=max(0,self.skip-1)
 def handle_data(self,data):
  if self.active and not self.skip:self.words.append(data)
 def text(self):return ' '.join(' '.join(self.words).split())
text=MainText(s).text();count=len(re.findall(r"\b[\w]+(?:[’'-][\w]+)*\b",text));assert count<=1900,count
p=site/'assets/site-search-index.json'; rows=json.loads(p.read_text(encoding='utf-8'));assert len(rows)==51
updates={'/collaborate.html':text,'/work/index.html':MainText(w).text()}
for url,body in updates.items():
 found=[r for r in rows if r['url']==url]; assert len(found)==1;found[0]['text']=body[:90000]
p.write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('R3 editorial refinement: words',count,'; 22 services and 16 learning topics; 2 illustration labels; 51 search rows')
