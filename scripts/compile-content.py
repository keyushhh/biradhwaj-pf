"""Compile verified portfolio copy into the mirrored publication and its CMS adapter.
Keep Framer layout/motion modules and binary byte offsets intact.
"""
from pathlib import Path
from html.parser import HTMLParser
import json,re,html,copy
ROOT=Path(__file__).resolve().parents[1]
C=json.loads((ROOT/'content/portfolio.json').read_text())
P=C['projects'];A=C['articles']
original=json.loads((ROOT/'reference/project-records-original.json').read_text())
journal=json.loads((ROOT/'reference/journal-records-original.json').read_text())
# Order matches the narrative's rendered sections, not the CMS schema's field order.
FIELDS=['fM51CJnkf','lqwSGb8R9','TrJ9IPIgM','MiaQVIA_j','WLOiLtgdz','ynjzhZ6iu']
def ast(sections,url=None):
 out=[1]
 for sec in sections:
  out.append([4,'h4',{'dir':'auto'},[5,sec['heading']]])
  for p in sec['paragraphs']:out.append([4,'p',{'dir':'auto'},[5,p]])
 if url:out.append([4,'p',{'dir':'auto'},[4,'a',{'href':url,'target':'_blank','rel':'noopener noreferrer'},[5,'Explore the project ↗']]])
 return json.dumps(out,ensure_ascii=False,separators=(',',':'))
def im(c):return {'src':c['image'],'alt':c['title']+' — project preview','pixelWidth':1600,'pixelHeight':1000}
records={};oldrecords={x['data']['id']['value']:x['data'] for x in original+journal}
for p in P:
 d=copy.deepcopy(oldrecords[p['id']]);values={'KVCXsWDZS':p['slug'],'rAITKxrzh':p['title'],'rS05UF0Io':p['summary'],'ERYmqqg82':p['tags'][0],'Dag0GQUu2':p['tags'][1],'vyzMKeGSA':p['role'],'B8NfttVrW':p['scope'],'MarT7bDIS':p['focus'],'IWcgMXwyy':p['platform']}
 for i,key in enumerate(FIELDS):values[key]=ast([p['sections'][i]],p['externalUrl'] if i==5 else None)
 for key,v in d.items():
  if v['type']=='responsiveimage':values[key]=im(p)
 for item in p.get('gallery',[]):
  values[item['field']]={k:item[k] for k in ['src','alt','pixelWidth','pixelHeight']}
 for k,v in values.items():d[k]['value']=v
 records[p['id']]=d
for a in A:
 old=next(x['data'] for x in journal if x['data']['yWi7i16Vm']['value']==a['oldSlug']);a['id']=old['id']['value'];d=copy.deepcopy(old)
 a['summary']=a['sections'][0]['paragraphs'][0]
 for k,v in {'uvjjJEyhK':a['title'],'yWi7i16Vm':a['slug'],'Sdu2CNWoE':ast(a['sections']),'MLT9u6sr_':im(a),'NKyqdh6gY':a['date'],'k_PaFcQ4E':a['summary'],'s01z5wmCs':'OwYaSskJl'}.items():d[k]['value']=v
 records[a['id']]=d
# Plain string transformations also apply to indexed slugs and CMS query cache keys.
replacements={}
for p in P:
 old=oldrecords[p['id']]
 for key in ['KVCXsWDZS','rS05UF0Io']:
  replacements[old[key]['value']]=records[p['id']][key]['value']
for a in A:
 old=oldrecords[a['id']]
 for key in ['uvjjJEyhK','yWi7i16Vm','k_PaFcQ4E']:
  replacements[old[key]['value']]=records[a['id']][key]['value']
replacements['Open to contract work, full-time roles, and interesting conversations about hard design problems.']='Building a complex product? I take on senior design roles and select contract projects. Tell me what you’re working on.'
replacements.update({'/blog':'/journal','/play-ground':'/playground','available for Q4 projects ots':'B2B, fintech & design systems','What dive into my work':'What drives my work',"I'm most energized by projects where I can dig into complex problems, collaborate with smart people, and ship things that genuinely improve someone's day.":'I design B2B products, fintech experiences, and systems that help teams build consistently. I work closely with product and engineering, from the first flow to the details in code.'})
# Store a stable baseline so repeated compilation remains deterministic.
BASE=ROOT/'reference/content-baseline';BASE.mkdir(exist_ok=True)
paths=[ROOT/'index.html',*(ROOT/'public').glob('**/index.html'),*(ROOT/'public/nudge').glob('*.mjs')]
for p in ([] if (BASE/'.complete').exists() else paths):
 rel=p.relative_to(ROOT);b=BASE/rel
 if p.suffix=='.html' and p!=ROOT/'index.html' and ('/'+str(p.relative_to(ROOT/'public').parent)) not in json.loads((ROOT/'reference/manifest.json').read_text())['routes']:continue
 if not b.exists() and (p.suffix!='.html' or 'data-framer' in p.read_text()):
  b.parent.mkdir(parents=True,exist_ok=True);b.write_text(p.read_text())
(BASE/'.complete').touch()
class Node:
 def __init__(self,t,a,start,inside,parent):self.tag=t;self.attrs=dict(a);self.start=start;self.inside=inside;self.end=inside;self.stop=inside;self.parent=parent;self.text=''
class Tree(HTMLParser):
 def __init__(self,s):
  super().__init__(convert_charrefs=True);self.source=s;self.lines=[0];self.nodes=[];self.stack=[]
  self.lines += [m.end() for m in re.finditer('\n',s)];self.feed(s)
 def pos(self):l,c=self.getpos();return self.lines[l-1]+c
 def handle_starttag(self,t,a):
  start=self.pos();n=Node(t,a,start,start+len(self.get_starttag_text()),self.stack[-1] if self.stack else None);self.nodes.append(n)
  if t not in {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}:self.stack.append(n)
 def handle_endtag(self,t):
  for i in range(len(self.stack)-1,-1,-1):
   if self.stack[i].tag==t:
    n=self.stack[i];n.end=self.pos();n.stop=n.end+len(t)+3;del self.stack[i:];break
 def handle_data(self,d):
  for n in self.stack:n.text+=d

def apply(s,pairs):
 for old,new in sorted(pairs.items(),key=lambda x:-len(x[0])):
  variants={html.escape(old,quote=False):html.escape(new,quote=False),json.dumps(old,ensure_ascii=False)[1:-1]:json.dumps(new,ensure_ascii=False)[1:-1],old:new}
  for a,b in variants.items():s=s.replace(a,b)
 return s
# About copy is matched by complete source paragraphs, avoiding changes to project names elsewhere.
about=Tree((BASE/'public/about/index.html').read_text());paras=[n.text for n in about.nodes if n.tag=='p']
starts={
'I spend my days':'I’m a Senior Product Designer based in Bengaluru. I design B2B software across telecom CRM, billing, analytics, and fintech, with a focus on making complex workflows easier to understand.',
"I've worked on teams":'My work connects product architecture, interface design, and engineering. I’ve built two design systems and work with React, design tokens, and reusable components to carry decisions through to implementation.',
"Currently, I'm":'I’m currently a Senior Product Designer at Wozku, working on core B2B products. Before that, I designed telecom CRM experiences at Glowingbud (Telna), including tools for carrier-scale eSIM operations.',
"When I'm not designing":'I also build tools and product concepts: Grid.Pe explores doorstep cash delivery, while System Studio makes design tokens and reusable primitives easier to inspect and use.',
'Before jumping':'I start with the task, the information, and the decisions a person needs to make. Mapping the workflow helps expose missing states and unnecessary steps before the interface takes shape.',
"Perfect conditions":'Enterprise products come with existing data models, permissions, technical limits, and established habits. I work with those conditions and make tradeoffs explicit with product and engineering.',
'The best work':'I work closely with engineers and product teams. Reading the code, discussing states, and reviewing implementation help keep the intended experience connected to what gets built.',
'Some of the most':'Loading, validation, permissions, and recovery states are part of the experience. I design those details alongside the main flow so people understand what happened and what they can do next.',
'Designing across scheduling':'Senior Product Designer · Core B2B. Designing enterprise product workflows, state models, and reusable foundations with product and engineering at Wozku.',
'Redesigned everything':'Senior Product Designer · Telecom CRM. Designed tools for carrier-scale eSIM operations, spanning CRM, billing, and analytics, and built a design system from the ground up at Glowingbud (Telna).',
'Led UX strategy':'Junior UI/UX Designer. Worked on mobile and web experiences for early-stage products at Appiness Interactive.',
'Joined when':'Graphic Designer. Created print and digital campaign work at Chillibreeze before moving into product design.'}
for t in paras:
 for prefix,new in starts.items():
  if t.startswith(prefix):replacements[t]=new
aboutonly={'Grid.Pe':'Wozku','eSIM CRM':'Glowingbud (Telna)','Northlight Consulting':'Appiness Interactive','System Studio':'Chillibreeze','Sep 2025 - Current':'2026 — Present','Mar 2024 - aug 2025':'2022 — 2026','Feb 2024 - dec 2024':'2021 — 2022','jan 2022 - dec 2023':'2017 — 2021'}
replacements.update({
'Designing digital products from the first idea to the final interface.':'Product flows and interfaces for B2B software, telecom operations, and fintech concepts.',
'Strong visual direction with thoughtful structure to create digital experiences that are as effective as they are memorable':'Responsive websites and coded prototypes that bring product ideas to life through interactive experiences.',
'Creative direction':'Coded prototyping',
'Framer Development':'Frontend Development',
'Building flexible visual systems that make products easier to design, build, and scale.':'Design tokens, reusable components, and documentation that connect design decisions to implementation.',
'Visual direction':'React prototypes','Brand Expression':'Interaction states','Creative Strategy':'Flow exploration','Art Direction':'Interface detail','Design Leadership':'Design engineering',
'Yes. Especially for multi stakeholder enterprise work like Design System, where a shared design language and reusable components are key to scaling the product.':'Yes. I have built two design systems. My work covers foundations, tokens, reusable components, and documentation; System Studio explores a shared workbench for design and engineering.',
'Four pillars: User Research to find the real problem, Interaction Design to shape the flow, Prototyping to test ideas fast, and Motion Design to polish the experience. Grid.Pe and eSIM CRM are good examples of this in action.':'I clarify the task and constraints, map flows and states, develop the interface, and work with engineering on implementation. Prototypes help resolve interaction questions before a product is built.',
'What does Creative Direction mean here?':'What does coded prototyping involve?',
"It's guiding the overall visual identity, tone, and experience across a project, making sure every design decision (color, motion, storytelling) stays consistent and serves the client's business goals.":'I build interactive prototypes in React to explore flows, responsive behaviour, and component states. Grid.Pe is a product concept; System Studio is an interactive design-token workbench.',
'Both. Alongside app/dashboard product design, Biradhwaj also designs websites and landing pages with a storytelling approach, not just visuals.':'Both. I design product interfaces and responsive websites, and build interactive prototypes to explore how they work.',
'Facebook':'Behance','Instagram':'Dribbble',"I'm available for new projects!":'Let’s talk about your product.',
'nothing big, still feels nice':'Grid.Pe — fintech concept','Brain’s messy, but it’s okay':'eSIM CRM — enterprise workflows','Good weather':'System Studio — design tokens','Random shot':'Design System — foundations','Tiny moments':'Grid.Pe — cash delivery flow','Not sure what I’m doing':'eSIM CRM — operational interfaces','bus bus bus':'System Studio — reusable primitives','flower!':'Design System — components','random shot':'Hey, I’m Biradhwaj','tiny moment!':'Design and code'
})
# Verified project images replace demo photography, including every srcset variant.
manifest=json.loads((ROOT/'reference/manifest.json').read_text())
image_map={}
for a in A:
 old=oldrecords[a['id']]['MLT9u6sr_']['value']
 src=old.get('src','');name=src.split('?')[0].split('/')[-1]
 name=re.sub(r'^[a-f0-9]{12}-','',name)
 image_map[name]=a['image']
playtree=Tree((BASE/'public/play-ground/index.html').read_text())
for i,n in enumerate([n for n in playtree.nodes if n.tag=='img'][:8]):
 name=re.sub(r'^[a-f0-9]{12}-','',n.attrs['src'].split('/')[-1])
 image_map[name]=P[i%4]['image']
image_map['jaipCY5FvgftEDz3qtilGNnLVk.png']='/assets/work/design-system-studio.webp'
image_map['wxpAecGN18uH8LxIHrSmqj7J5s.png']='/assets/work/portrait.webp'
image_map['BpemFTgeHqmOEbavaTetbkDYBn0.png']='/assets/work/design-system-studio.webp'
for remote,local in manifest['assets'].items():
 name=remote.split('?')[0].split('/')[-1]
 if name in image_map:
  replacements[remote]=image_map[name];replacements[local]=image_map[name]
replacements.update({'my workspace':'my workbench',' - My Framer Site':' | Biradhwaj Senapati','Nudge is a bold, personality-driven portfolio template for product designers who want to stand out. Built for storytelling, not just showcasing.':'Biradhwaj Senapati is a Senior Product Designer in Bengaluru, working on B2B products, fintech concepts, telecom CRM, and design systems.','https://www.facebook.com/':'https://www.behance.net/biradhwaj','https://www.instagram.com/':'https://dribbble.com/biradhwaj','https://www.linkedin.com/':'https://www.linkedin.com/in/biradhwaj/','take a photos of a man':'Biradhwaj Senapati','a bird on the circle':'System Studio design-token workbench'})
# Replace only SVG path geometry; links, colours, sizes, and hover motion stay intact.
contact_module=(BASE/'public/nudge/BtP3pvF_fYTo_Pg8rSB-HB_aaFqbK-TxzQyB0k7Exy4.9TbPansf.mjs').read_text()
for match in re.finditer(r'n6coU5zGX:`(.*?)`[^`]*?(?:.*?)VyONsZJ7g:`(Facebook|Instagram)`',contact_module,re.S):
 brand={'Facebook':'behance','Instagram':'dribbble'}[match[2]]
 oldpath=re.search(r'<path d="([^"]+)"',match[1])
 newpath=re.search(r'<path d="([^"]+)"',(ROOT/'content/icons'/f'{brand}.svg').read_text())
 if oldpath and newpath:replacements[oldpath[1]]=newpath[1]
# Runtime adapter modifies typed records after decoding, preserving binary storage indexes.
js='''// Generated by scripts/compile-content.py from content/portfolio.json.
(() => {
const records = RECORDS;
const pairs = PAIRS;
const previous = window.kageContentText;
window.kageContentText = value => { let s=previous ? previous(value) : value; for(const [a,b] of pairs)s=s.split(a).join(b); return s; };
window.kageProjectContentText = window.kageContentText;
window.kageRecord = data => records[data.id?.value] || data;
})();
'''.replace('RECORDS',json.dumps(records,ensure_ascii=False)).replace('PAIRS',json.dumps(list(replacements.items()),ensure_ascii=False))
(ROOT/'public/portfolio-content.js').write_text(js)

def richhtml(sections,url=None):
 s=''
 for sec in sections:
  s+='<h4 dir="auto" class="framer-text framer-styles-preset-jjv5nu">'+html.escape(sec['heading'])+'</h4>'
  s+=''.join('<p dir="auto" class="framer-text framer-styles-preset-163ovsm">'+html.escape(t)+'</p>' for t in sec['paragraphs'])
 if url:s+='<p class="framer-text framer-styles-preset-163ovsm"><a class="framer-text" href="'+url+'" target="_blank" rel="noopener noreferrer">Explore the project ↗</a></p>'
 return s

def graphfix(m):
 arr=json.loads(m[2])
 def val(i):
  x=arr[i]
  if isinstance(x,dict):return {k:val(v) for k,v in x.items()}
  if isinstance(x,list):return [val(v) if isinstance(v,int) and v>=0 else v for v in x]
  return x
 def enc(x):
  i=len(arr);arr.append(None)
  arr[i]={k:enc(v) for k,v in x.items()} if isinstance(x,dict) else [enc(v) for v in x] if isinstance(x,list) else x
  return i
 for node in list(arr):
  if not isinstance(node,dict):continue
  for prefix in ['', 'nextItemId.', 'previousItemId.']:
   for key,group in [('rAITKxrzh',P),('uvjjJEyhK',A)]:
    if prefix+key not in node:continue
    typedtitle=val(node[prefix+key])
    if not isinstance(typedtitle,dict):continue
    title=typedtitle.get('value')
    c=next((c for c in group if title in [c['title'],oldrecords[c['id']][key]['value']]),None)
    if not c:continue
    for field,typed in records[c['id']].items():
     target=prefix+field
     if target not in node:continue
     value=copy.deepcopy(typed)
     if value['type']=='richtext':
      prior=val(node[target]);collection=prior['value'].get('collectionId','') if isinstance(prior['value'],dict) else ''
      value['value']={'collectionId':collection,'pointer':value['value']}
     node[target]=enc(value)
 return m[1]+json.dumps(arr,ensure_ascii=False,separators=(',',':'))+m[3]

redirects={'/blog':'/journal','/play-ground':'/playground','/test/careers':'/about'}
for p in P:redirects['/case-study/'+p['oldSlug']]='/case-study/'+p['slug']
for a in A:
 redirects['/blog/'+a['oldSlug']]='/journal/'+a['slug']
 redirects['/journal/'+a['oldSlug']]='/journal/'+a['slug']
for source in BASE.rglob('*'):
 if not source.is_file() or source.name=='.complete':continue
 rel=source.relative_to(BASE);s=source.read_text();route='/'+str(rel.parent).removeprefix('public/')
 c=next((p for p in P if route=='/case-study/'+p['oldSlug']),None)
 article=next((a for a in A if route=='/blog/'+a['oldSlug']),None)
 if source.suffix=='.html':
  tree=Tree(s);patches=[]
  if c and c.get('gallery'):
   project_images=[n for n in tree.nodes if n.tag=='img' and n.attrs.get('src')==c['image']]
   for node,item in zip(project_images[1:],c['gallery']):
    tag=s[node.start:node.inside]
    tag=re.sub(r'\s(?:src|srcset|alt)="[^"]*"','',tag)
    tag=tag[:-1]+' src="'+item['src']+'" alt="'+html.escape(item['alt'],quote=True)+'">'
    patches.append((node.start,node.inside,tag))
  for n in tree.nodes:
   if n.attrs.get('data-framer-component-type')!='RichTextContainer':continue
   new=None
   if c:
    for i,field in enumerate(FIELDS):
     oldast=json.loads(oldrecords[c['id']][field]['value']);first=oldast[1][-1][-1]
     if n.text.startswith(first):new=richhtml([c['sections'][i]],c['externalUrl'] if i==5 else None);break
   if article and n.text.startswith(json.loads(oldrecords[article['id']]['Sdu2CNWoE']['value'])[1][-1][-1]):new=richhtml(article['sections'])
   if new:patches.append((n.inside,n.end,new))
  for start,end,new in sorted(patches,reverse=True):s=s[:start]+new+s[end:]
  s=re.sub(r'(<script[^>]*type="framer/handover"[^>]*>)(.*?)(</script>)',graphfix,s,flags=re.S)
  if c:
   # SSR metadata corresponds to runtime CMS override.
   pairs={oldrecords[c['id']][k]['value']:records[c['id']][k]['value'] for k in ['vyzMKeGSA','B8NfttVrW','MarT7bDIS','IWcgMXwyy','ERYmqqg82','Dag0GQUu2']}
   for old,new in pairs.items():s=s.replace('>'+html.escape(old)+'<','>'+html.escape(new)+'<')
   s=s.replace('>Timeline<','>Scope<').replace('>team<','>Focus<')
   s=re.sub(r'<time\b[^>]*>.*?</time>','Project overview',s)
  if route in ['/','/case-study','/.'] or c:
   s=re.sub(r'>(?:Mar 19, 2026|Mar 2, 2026|Jan 2, 2025)<','>Project overview<',s)
  if article:s=s.replace('Mar 19, 2026','Nov 13, 2026')
  if article:s=re.sub(r'(<time\b[^>]*>).*?(</time>)',r'\g<1>Nov 13, 2026\2',s)
  if '/portfolio-content.js' not in s:s=s.replace('</head>','<script src="/portfolio-content.js"></script></head>')
  if route=='/about':
   # Only the timeline labels are renamed; preserve references in the biography.
   for old,new in aboutonly.items():s=s.replace('>'+old+'<','>'+new+'<')
  # Replace complete text nodes, including animated character spans, while hydration restores motion.
  tree=Tree(s);patches=[]
  for n in tree.nodes:
   if n.tag=='h1' and c:patches.append((n.inside,n.end,html.escape(c['title'])))
   elif n.tag in ['p','h1','h2','h3','h4','h5','h6'] and n.text in replacements:patches.append((n.inside,n.end,html.escape(replacements[n.text])))
  for start,end,new in sorted(patches,reverse=True):s=s[:start]+new+s[end:]
  s=apply(s,replacements)
  if route=='/services':
   old='Design tokens, reusable components, and documentation that connect design decisions to implementation.'
   i=s.rfind(old,0,s.find('<script type="framer/handover"'))
   if i>=0:s=s[:i]+'Interactive React prototypes for exploring flows, responsive behaviour, and component states.'+s[i+len(old):]
  if c:s=re.sub(r'(<title>).*?(</title>)',lambda m:m[1]+c['title']+' | Biradhwaj Senapati'+m[2],s)
  if article:s=re.sub(r'(<title>).*?(</title>)',lambda m:m[1]+article['title']+' | Journal'+m[2],s)
  dest=ROOT/rel
  if c:dest=ROOT/'public/case-study'/c['slug']/'index.html'
  elif article:dest=ROOT/'public/journal'/article['slug']/'index.html'
  elif route=='/blog':dest=ROOT/'public/journal/index.html'
  elif route=='/play-ground':dest=ROOT/'public/playground/index.html'
  elif route=='/test/careers':continue
 else:
  if source.name.startswith(('hu3yniggG.','D8jD2HbSE.')):s=re.sub(r'data:([a-zA-Z_$]+)\.getData\(\)',r'data:window.kageRecord(\1.getData())',s)
  if source.name.startswith('hu3yniggG.'):
   s=s.replace('return o}serialize()', 'return o.sortEntries(),o}serialize()')
  if source.name.startswith('D8jD2HbSE.'):
   s=s.replace('return s}serialize()', 'return s.sortEntries(),s}serialize()').replace('return e.textDecoder.decode(n)', 'return window.kageContentText(e.textDecoder.decode(n))')
   s=s.replace('pointer:s,data:a}', 'pointer:s,data:window.kageRecord(a)}').replace('pointer:c,data:s}', 'pointer:c,data:window.kageRecord(s)}')
  if source.name.startswith('rhTGDhZW'):
   s=s.replace('Mar 19, 2026','Nov 13, 2026')
  if source.name.startswith('ghhEsyYxG8'):
   # Timeline prop is distinct from prose.
   for old,new in aboutonly.items():s=s.replace('xLqLyNMp1:`'+old+'`','xLqLyNMp1:`'+new+'`')
   for old,new in aboutonly.items():
    if old[0].islower() or old.startswith(('Sep','Mar','Feb')):s=s.replace('`'+old+'`','`'+new+'`')
  if source.name.startswith('jFDzg-Fq9'):
   s=s.replace('text:a(`time`,{dateTime:y,children:rt})','text:`Project overview`').replace('children:`Timeline`','children:`Scope`').replace('children:`team`','children:`Focus`')
  s=s.replace('hHixhb3Sw:tr(i,Te)','hHixhb3Sw:`Project overview`').replace('cVyaClw4d:U(n,k)','cVyaClw4d:`Project overview`')
  s=apply(s,replacements)
  if 'children:`Coded prototyping`' in s or 'Coded prototyping' in s:
   old='Design tokens, reusable components, and documentation that connect design decisions to implementation.'
   i=s.rfind(old)
   if i>=0:s=s[:i]+'Interactive React prototypes for exploring flows, responsive behaviour, and component states.'+s[i+len(old):]
  dest=ROOT/rel
 if source.suffix=='.html':
  title=(c['title']+' | Biradhwaj Senapati') if c else (article['title']+' | Journal') if article else ('Biradhwaj Senapati | Product Designer')
  description=c['summary'] if c else article['summary'] if article else 'Biradhwaj Senapati is a Senior Product Designer in Bengaluru, working on B2B products, fintech concepts, telecom CRM, and design systems.'
  def meta(m):
   tag=m[0]
   if re.search(r'(?:name|property)="(?:description|og:description|twitter:description)"',tag):tag=re.sub(r'content="[^"]*"','content="'+html.escape(description,quote=True)+'"',tag)
   if re.search(r'(?:name|property)="(?:og:title|twitter:title)"',tag):tag=re.sub(r'content="[^"]*"','content="'+html.escape(title,quote=True)+'"',tag)
   return tag
  s=re.sub(r'<meta\b[^>]*>',meta,s)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(s)
# Legacy bookmarks remain usable on static hosts as well as Vite.
for old,new in redirects.items():
 dest=ROOT/'public'/old.strip('/')/'index.html';dest.parent.mkdir(parents=True,exist_ok=True)
 dest.write_text('<!doctype html><html><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url='+new+'"><title>Page moved</title></head><body><a href="'+new+'">Continue</a><script>location.replace('+json.dumps(new)+'+location.search+location.hash)</script></body></html>')
(ROOT/'content/redirects.json').write_text(json.dumps(redirects,indent=2))
canonical_routes=['/about','/case-study','/services','/contact','/journal','/playground']+['/case-study/'+p['slug'] for p in P]+['/journal/'+a['slug'] for a in A]
(ROOT/'vercel.json').write_text(json.dumps({'trailingSlash':False,'redirects':[{'source':a,'destination':b,'permanent':True} for a,b in redirects.items()],'rewrites':[{'source':route,'destination':route+'/index.html'} for route in canonical_routes]},indent=2))
print('Compiled four verified project narratives, eight original articles, and profile content.')
