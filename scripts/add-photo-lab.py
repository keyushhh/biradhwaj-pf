"""Adds Photo Lab as a fifth project. Runs after compile-content.py, which rewrites the pages from their baseline
(npm run content does both). The site's four projects live in Framer's own database files; this appends a fifth record
to them, then gives the home page, the list and the project page the same card and text the others have."""
from pathlib import Path
import json,re,html,struct
ROOT=Path(__file__).resolve().parents[1];PUB=ROOT/'public';N=PUB/'nudge';KEPT=ROOT/'reference/cms-original'
P=json.loads((ROOT/'content/photo-lab.json').read_text());BASED_ON='Grid.Pe'
FIELDS=['fM51CJnkf','WLOiLtgdz','lqwSGb8R9','TrJ9IPIgM','MiaQVIA_j','ynjzhZ6iu']   # as the page shows them, set below from the page itself
def once(s,a,b):
 assert s.count(a)==1,(s.count(a),a[:120]);return s.replace(a,b)

# --- Framer's .framercms format: length-prefixed strings, then a type byte before every value
class R:
 def __init__(s,b):s.b=b;s.o=0
 def n(s,f):
  v=struct.unpack_from('>'+f,s.b,s.o)[0];s.o+=struct.calcsize('>'+f);return v
 def str(s):
  n=s.n('I');v=s.b[s.o:s.o+n];s.o+=n;return v.decode()
 def val(s):
  t=s.n('B')
  if t==0:return None
  if t==4:return t,s.n('q')
  if t==11:
   assert s.n('b')==1;return t,s.str()
  assert t in (10,12),t;return t,s.str()
def ws(s):b=s.encode();return struct.pack('>I',len(b))+b
def wv(v):
 if v is None:return b'\0'
 t,x=v
 return bytes([t])+(struct.pack('>q',x) if t==4 else b'\1'+ws(x) if t==11 else ws(x))

compiled=(PUB/'portfolio-content.js').read_text()
others=json.loads(re.search(r'const records = (.*);\nconst pairs',compiled)[1]);pairs=json.loads(re.search(r'const pairs = (.*);\n',compiled)[1])
base=next(r for r in others.values() if r.get('rAITKxrzh',{}).get('value')==BASED_ON)
source=json.loads((ROOT/'content/portfolio.json').read_text())['projects'];old=next(p for p in source if p['title']==BASED_ON)
# which text field holds which section
for i,sec in enumerate(old['sections']):FIELDS[i]=next(k for k,v in base.items() if v['type']=='richtext' and json.loads(v['value'])[1][-1][-1]==sec['heading'])
def ast(i):
 s=P['sections'][i];out=[1,[4,'h4',{'dir':'auto'},[5,s['heading']]]]+[[4,'p',{'dir':'auto'},[5,p]] for p in s['paragraphs']]
 if i==5:out.append([4,'p',{'dir':'auto'},[4,'a',{'href':P['externalUrl'],'target':'_blank','rel':'noopener noreferrer'},[5,P['linkText']]]])
 return json.dumps(out,ensure_ascii=False,separators=(',',':'))
W,H=2000,1161
def img(src,alt):return {'src':src,'alt':alt,'pixelWidth':W,'pixelHeight':H}
day=P['date']+'T00:00:00.000Z'
new={'id':P['id'],'createdAt':day,'updatedAt':day,'nextItemId':P['nextId'],'KVCXsWDZS':P['slug'],'N9PVOHoUg':day,'rAITKxrzh':P['title'],'rS05UF0Io':P['summary'],'v80eqeLsH':img(P['image'],P['title']+' — project preview'),
 'ERYmqqg82':P['tags'][0],'Dag0GQUu2':P['tags'][1],'vyzMKeGSA':P['role'],'B8NfttVrW':P['scope'],'MarT7bDIS':P['focus'],'IWcgMXwyy':P['platform'],**{k:ast(i) for i,k in enumerate(FIELDS)},**{g['field']:img(g['src'],g['alt']) for g in P['gallery']}}
new={k:{'type':base[k]['type'],'value':v} for k,v in new.items()}
# the pages swap old words for new ones as they read the database: none of them may be in this text
for a,b in pairs:
 for k,v in new.items():assert a not in json.dumps(v['value'],ensure_ascii=False) or a==b,(a,k)

# --- the database, written afresh with only this portfolio's words: each collection's records, then an entry for every record in each of its indexes
from datetime import datetime
def typed(v):
 if v is None:return None
 k,x=v['type'],v['value']
 if x is None:return None
 if k=='date':return 4,int(datetime.fromisoformat(x.replace('Z','+00:00')).timestamp()*1000)
 if k=='responsiveimage':return 10,json.dumps(x,ensure_ascii=False,separators=(',',':'))
 return {'richtext':11,'enum':5}.get(k,12),x
def database(name,records):
 chunk=next(KEPT.glob('*'+name+'-chunk*'));index=next(KEPT.glob('*'+name+'-index*'));rows=[];out=struct.pack('>I',len(records))
 for r in records:
  b=struct.pack('>H',len(r))+b''.join(ws(k)+wv(typed(v)) for k,v in r.items());rows.append((r,(0,len(out),len(b))));out+=b
 (N/chunk.name).write_bytes(out);mod=next(N.glob(name+'.*.mjs'));m=mod.read_text();raw=index.read_bytes();out=b'';moved=[]
 for a,b in re.findall(r'range:\{from:(\d+),to:(\d+)\}',m):
  r=R(raw[int(a):int(b)]);coll=r.str();names=[r.str() for _ in range(r.n('B'))];exact='"type":1' in coll
  key=lambda v:(v is not None,(v[1] if exact or not isinstance(v[1],str) else v[1].lower()) if v else 0)
  lines=sorted([([typed(rec.get(k)) for k in names],at) for rec,at in rows],key=lambda x:[key(v) for v in x[0]])
  part=ws(coll)+bytes([len(names)])+b''.join(map(ws,names))+struct.pack('>I',len(lines))+b''.join(b''.join(map(wv,v))+struct.pack('>HII',*w) for v,w in lines)
  moved.append((len(out),len(out)+len(part)));out+=part
 (N/index.name).write_bytes(out);it=iter(moved)
 mod.write_text(re.sub(r'range:\{from:\d+,to:\d+\}',lambda _:'range:{from:%d,to:%d}'%next(it),m))
def kept(name):return [others[x['data']['id']['value']] for x in json.loads((ROOT/'reference'/name).read_text())]
database('hu3yniggG',kept('project-records-original.json')+[new])
A=json.loads((ROOT/'content/photo-lab-article.json').read_text())
def story(parts):
 out=[1]
 for s in parts:out+=[[4,'h4',{'dir':'auto'},[5,s['heading']]]]+[[4,'p',{'dir':'auto'},[5,p]] for p in s['paragraphs']]
 return json.dumps(out+[[4,'p',{'dir':'auto'},[4,'a',{'href':P['externalUrl'],'target':'_blank','rel':'noopener noreferrer'},[5,P['linkText']]]]],ensure_ascii=False,separators=(',',':'))
journal=kept('journal-records-original.json')
note={k:{'type':journal[0][k]['type'],'value':v} for k,v in {'id':A['id'],'createdAt':A['date'],'updatedAt':A['date'],'uvjjJEyhK':A['title'],'yWi7i16Vm':A['slug'],'Sdu2CNWoE':story(A['sections']),'MLT9u6sr_':img(A['image'],'Photo Lab — project preview'),'s01z5wmCs':'OwYaSskJl','NKyqdh6gY':A['date'],'k_PaFcQ4E':A['sections'][0]['paragraphs'][0]}.items()}
database('D8jD2HbSE',journal+[note])

# --- what a page was drawn with: a flat list in which every value is a position in it
HANDOVER=re.compile(r'(<script[^>]*type="framer/handover"[^>]*>)(.*?)(</script>)',re.S)
def enc(arr,x):
 i=len(arr);arr.append(None)
 arr[i]={k:enc(arr,v) for k,v in x.items()} if isinstance(x,dict) else [enc(arr,v) for v in x] if isinstance(x,list) else x
 return i
def plain(k):
 v=new[k];return {'type':v['type'],'value':{'collectionId':'','pointer':v['value']} if v['type']=='richtext' else v['value']}
def handover(s,change):
 def f(x):
  arr=json.loads(x[2]);change(arr);return x[1]+json.dumps(arr,ensure_ascii=False,separators=(',',':'))+x[3]
 s,n=HANDOVER.subn(f,s);assert n==1;return s
esc=lambda t:html.escape(t,quote=True)
def element(s,start):
 """The whole <div> that opens at `start`."""
 depth=0
 for x in re.finditer(r'<div\b|</div>',s[start:]):
  depth+=1 if x[0]!='</div>' else -1
  if depth==0:return s[start:start+x.end()]
def retext(card,p):
 """A copied card with this project's words and picture. Its letters are drawn one by one until the page wakes up: here they are whole."""
 texts={'h':P['title'],'p':P['summary']}
 def block(x):
  inside=re.sub(r'<[^>]+>','',x[3]);t=html.unescape(inside)
  want=P['title'] if x[2][0]=='h' else {p['tags'][0]:P['tags'][0],p['tags'][1]:P['tags'][1],'Project overview':P['scope']}.get(t) or (P['summary'] if '<span' in x[3] or t==p['summary'] else None)
  return x[1]+(esc(want) if want else x[3])+x[4]
 card=re.sub(r'(<(h[1-6]|p)\b[^>]*>)(.*?)(</\2>)',block,card,flags=re.S)
 card=re.sub(r'\ssrcset="[^"]*"','',card);card=card.replace(p['image'],P['image'])
 return re.sub(r'alt="[^"]*project preview"','alt="'+esc(P['title'])+' — project preview"',card).replace('/case-study/'+p['slug'],'/case-study/'+P['slug'])

# --- the project page, from Grid.Pe's
s=(PUB/'case-study'/old['slug']/'index.html').read_text()
h=HANDOVER.search(s);s=s[:h.start()]+'@@HANDOVER@@'+s[h.end():]
for g,n in zip(old['gallery'],P['gallery']):s=s.replace(g['src'],n['src']).replace(esc(g['alt']),esc(n['alt']))
for i,sec in enumerate(old['sections']):
 a=s.index('>'+html.escape(sec['heading'])+'</h4>');a=s.rindex('<h4',0,a);b=s.index('</div>',a)
 t=P['sections'][i];cls='class="framer-text framer-styles-preset-163ovsm"'
 body='<h4 dir="auto" class="framer-text framer-styles-preset-jjv5nu">'+html.escape(t['heading'])+'</h4>'+''.join('<p dir="auto" '+cls+'>'+html.escape(p)+'</p>' for p in t['paragraphs'])
 if i==5:body+='<p '+cls+'><a class="framer-text" href="'+P['externalUrl']+'" target="_blank" rel="noopener noreferrer">'+P['linkText']+'</a></p>'
 s=s[:a]+body+s[b:]
s=s.replace(old['image'],P['image']).replace(esc(old['summary']),esc(P['summary'])).replace('/case-study/'+old['slug'],'/case-study/'+P['slug'])
s=once(s,'&quot;KVCXsWDZS&quot;:&quot;'+old['slug'],'&quot;KVCXsWDZS&quot;:&quot;'+P['slug'])
for a,b in [*zip(old['tags'],P['tags']),*((old[k],P[k]) for k in ['role','scope','focus','platform'])]:s=s.replace('>'+html.escape(a)+'<','>'+html.escape(b)+'<')
s=s.replace(old['title'],P['title'])
def page(arr):
 for node in list(arr):
  if isinstance(node,dict) and 'rAITKxrzh' in node and arr[arr[node['rAITKxrzh']]['value']]==old['title']:
   for k in new:
    if k in node:node[k]=enc(arr,plain(k))
   break
 else:raise SystemExit('no record on the page')
 for i,v in enumerate(arr):
  if isinstance(v,str) and '"value":"'+old['slug']+'"' in v:arr[i]=v.replace('"value":"'+old['slug']+'"','"value":"'+P['slug']+'"')
s=handover(s.replace('@@HANDOVER@@',h[0]),page)
# the demo, as a button under the title too: in the page as sent, and in the code that redraws it
s=once(s,'</div></div><div class="framer-176roea"','</div><a class="live-demo" href="'+P['externalUrl']+'" target="_blank" rel="noopener noreferrer">'+P['linkText']+'</a></div><div class="framer-176roea"')
f=next(N.glob('jFDzg*.mjs'));f.write_text(once(f.read_text(),']}),o(`div`,{className:`framer-176roea`',',b===`'+P['title']+'`&&a(`a`,{className:`live-demo`,href:`'+P['externalUrl']+'`,target:`_blank`,rel:`noopener noreferrer`,children:`'+P['linkText']+'`})]}),o(`div`,{className:`framer-176roea`'))
dest=PUB/'case-study'/P['slug']/'index.html';dest.parent.mkdir(exist_ok=True);dest.write_text(s)

# --- the list: one card more, after the last
last=source[-1];f=PUB/'case-study/index.html';s=f.read_text()
at=[x.start() for x in re.finditer(r'<div class="framer-1fx0h3y"',s)];card=element(s,at[-1]);end=at[-1]+len(card)
s=s[:end]+retext(card,last)+s[end:]
def listed(arr):
 rows=next(v for v in arr if isinstance(v,list) and len(v)==len(source) and all(isinstance(i,int) and isinstance(arr[i],dict) and 'rAITKxrzh' in arr[i] for i in v))
 rows.append(enc(arr,{k:plain(k) for k in arr[rows[0]]}))
f.write_text(handover(s,listed))
f=next(N.glob('dCzIeJ1z*.mjs'));f.write_text(once(f.read_text(),'cVyaClw4d:`Project overview`','cVyaClw4d:t===`'+P['slug']+'`?`'+P['scope']+'`:`Project overview`'))

# --- the home page: each card is written out by hand there, so the fifth is a copy of the first in another colour
GREEN='var(--token-5572d352-4df4-4ec3-ad7e-a66a084483f0, rgb(46, 182, 125))'
f=next(N.glob('HnCPznE0*.mjs'));s=f.read_text()
a=s.index('m(`div`,{className:`framer-18wve3s`');b=s.index(',m(`div`,{className:`framer-1ih88mc`',a);five=s[a:b]
TAB='--token-1892785e-8581-4826-b411-015017430ad3'   # the folder tab takes its colour from this, in the site's own styles
blue=re.search(r'w9lvJIC3K:`(var\(--token-[^`]*)`',five)[1]
five=re.sub(r'id:[\w$]+,ref:[\w$]+,','id:`pj5`,style:{"'+TAB+'":`rgb(46, 182, 125)`},',five,count=1);five=once(five,'query:rr()','query:rr5()').replace('Hk6Lmv1yh','Ph5Lmv1yh').replace('Project 1','Project 5').replace('project 01','project 05')
five=re.sub(r',yRt28Ieqx:[\w$]+','',five).replace(blue,GREEN);five=once(five,'`Project overview`','`'+P['scope']+'`')
for i in set(re.findall(r'layoutId:`(\w+)`',five)):five=five.replace('layoutId:`'+i+'`','layoutId:`'+i+'5`')
c=s.index('m(`div`,{className:`framer-x9srd7`');depth=0
for x in re.finditer(r'`[^`]*`|[()]',s[c:]):          # to the end of the fourth card's call
 if x[0]=='(':depth+=1
 elif x[0]==')':
  depth-=1
  if depth==0:c+=x.end();break
s=s[:c]+','+five+s[c:]
q=re.search(r'rr=(\(\)=>\(\{from:\{alias:`Hk6Lmv1yh`.*?\}\]\}\)),',s,re.S)
s=s[:q.start()]+'rr5='+once(q[1].replace('Hk6Lmv1yh','Ph5Lmv1yh'),'offset:{type:`LiteralValue`,value:0}','offset:{type:`LiteralValue`,value:4}')+','+s[q.start():]
s=once(s,',rr,ir,ar,or,sr,',',rr,rr5,ir,ar,or,sr,');s=once(s,'return ve([()=>i.preload(),','return ve([()=>C.get(rr5(),n,r).preload(),()=>i.preload(),')
f.write_text(s)
f=ROOT/'index.html';s=f.read_text();first=source[0]
a=s.index('<div class="framer-18wve3s"');card=retext(element(s,a),first).replace('id="pj1"','id="pj5" style="'+TAB+':rgb(46, 182, 125)"').replace('Project 1','Project 5').replace('project 01','project 05').replace(blue,GREEN)
a=s.index('<div class="framer-x9srd7"');a+=len(element(s,a));s=s[:a]+card+s[a:]
def home(arr):
 cache=arr[arr[0]['0'] if isinstance(arr[0]['0'],int) else 0];assert arr[cache[0]]=='Map' if isinstance(cache[0],int) else cache[0]=='Map',cache[:3]
 key=arr[cache[1]];assert 'Hk6Lmv1yh' in key;row=arr[arr[cache[2]][0]]
 cache.append(enc(arr,key.replace('Hk6Lmv1yh','Ph5Lmv1yh').replace('"offset":{"type":"LiteralValue","value":0}','"offset":{"type":"LiteralValue","value":4}')));cache.append(enc(arr,[{k:plain(k) for k in row}]))
f.write_text(handover(s,home))

# --- the journal: a card more in the list, and the article, from another one that shows the same three beside it
def plainof(v):return {'type':v['type'],'value':{'collectionId':'','pointer':v['value']} if v['type']=='richtext' else v['value']}
articles=json.loads((ROOT/'content/portfolio.json').read_text())['articles']
f=PUB/'journal/index.html';s=f.read_text();last_a=articles[-1]
at=[x.start() for x in re.finditer(r'<div class="framer-1lh8ryq"',s)];card=element(s,at[-1]);end=at[-1]+len(card)
card=card.replace(html.escape(last_a['title']),html.escape(A['title'])).replace(last_a['slug'],A['slug']).replace(last_a['image'],A['image'])
s=s[:end]+card+s[end:]
def listed_a(arr):
 rows=next(v for v in arr if isinstance(v,list) and len(v)==len(articles) and all(isinstance(i,int) and isinstance(arr[i],dict) and 'uvjjJEyhK' in arr[i] for i in v))
 rows.append(enc(arr,{k:plainof(note[k]) for k in arr[rows[0]]}))
f.write_text(handover(s,listed_a))
o=next(a for a in articles if a['slug']=='useful-empty-and-error-states');s=(PUB/'journal'/o['slug']/'index.html').read_text()
a=s.index('>'+html.escape(o['sections'][0]['heading'])+'</h4>');a=s.rindex('<h4',0,a);b=s.index('</div>',a);cls='class="framer-text framer-styles-preset-163ovsm"'
s=s[:a]+''.join('<h4 dir="auto" class="framer-text framer-styles-preset-jjv5nu">'+html.escape(x['heading'])+'</h4>'+''.join('<p dir="auto" '+cls+'>'+html.escape(p)+'</p>' for p in x['paragraphs']) for x in A['sections'])+'<p '+cls+'><a class="framer-text" href="'+P['externalUrl']+'" target="_blank" rel="noopener noreferrer">'+P['linkText']+'</a></p>'+s[b:]
i=s.index(o['image'],s.index('<body'));a=s.rindex('<img',0,i);b=s.index('>',a);s=s[:a]+s[a:b].replace(o['image'],A['image'])+s[b:]
cut=s.index('<body');head=s[:cut].replace(o['image'],A['image']);s=head+s[cut:]
was=json.loads(json.dumps(o));sm=o['sections'][0]['paragraphs'][0]
s=s.replace(esc(sm),esc(note['k_PaFcQ4E']['value'])).replace(html.escape(o['title'],quote=False),html.escape(A['title'],quote=False)).replace(o['slug'],A['slug'])
def article(arr):
 for node in list(arr):
  if isinstance(node,dict) and 'Sdu2CNWoE' in node:
   for k in node:
    if k in note:node[k]=enc(arr,plainof(note[k]))
   break
 else:raise SystemExit('no article on the page')
s=handover(s,article);dest=PUB/'journal'/A['slug']/'index.html';dest.parent.mkdir(exist_ok=True);dest.write_text(s)

# --- addresses
f=ROOT/'vercel.json';v=json.loads(f.read_text());route='/case-study/'+P['slug'];v['rewrites']+=[{'source':r,'destination':r+'/index.html'} for r in [route,'/journal/'+A['slug']]];f.write_text(json.dumps(v,indent=2))
f=PUB/'sitemap.xml';s=f.read_text();line='<url><loc>https://biradhwaj.vercel.app/case-study/%s</loc></url>\n'
if route not in s:f.write_text(once(s,line%last['slug'],line%last['slug']+line%P['slug']))
s=f.read_text();route='https://biradhwaj.vercel.app/journal/'+A['slug']
if route not in s:f.write_text(s.replace('</urlset>','<url><loc>'+route+'</loc></url>\n</urlset>'))
print('Added '+P['title']+' as project five.')
