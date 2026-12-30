"""The last step of npm run content: the playground's tools go in, and what the original template left behind comes out
(its links, name, stamps, demo pages and file addresses). Licence notices of the open-source libraries stay."""
from pathlib import Path
import json,re,shutil,html
ROOT=Path(__file__).resolve().parents[1];PUB=ROOT/'public';OLD=PUB/'nudge';NEW=PUB/'site';HOME='https://biradhwaj.vercel.app'
def once(s,a,b):
 assert s.count(a)==1,(s.count(a),a[:120]);return s.replace(a,b)
def edit(pattern,change):
 f=next(OLD.glob(pattern));f.write_text(change(f.read_text()))

# --- the playground: cards lead to their own case study, Photo Lab joins them, and the canvas hands itself to playground-kit.js
WORK={'gridpe':'gridpe','esim-crm':'esim-crm','design-system-studio':'system-studio','design-system':'design-system','photo-lab':'photo-lab'}
NOTE='Photo Lab — light you can move'
def play(s):
 i=s.index('items:[{fontFamily');j=s.index('],layoutId',i);items=re.findall(r'\{fontFamily.*?\}(?=,\{fontFamily|$)',s[i+7:j],re.S);assert len(items)==8,len(items)
 lab=items[0].replace('KdtvXUYgP','PhLabPlay').replace('gridpe.webp','photo-lab.webp').replace('Grid.Pe — fintech concept',NOTE).replace('size:300','size:260');assert NOTE in lab
 def link(x):
  name=re.search(r'image:`/assets/work/([\w-]+)\.webp`',x)[1];return re.sub(r'link:`[^`]*`,linkNewTab:!\d','link:`/case-study/'+WORK[name]+'`,linkNewTab:!0',x)
 s=s[:i+7]+','.join(map(link,items+[lab]))+s[j:]
 s,n=re.subn(r'(return t&&|t&&)N\.set\(t,\{x:s\.current\.x,y:s\.current\.y,rotation:e\.rotation\}\)',r'\1(t.place=s.current,N.set(t,{x:s.current.x,y:s.current.y,rotation:e.rotation}))',s);assert n==1,n
 s,n=re.subn(r't&&N\.set\(t,\{x:c\.current\.x,y:c\.current\.y,rotation:e\.rotation\}\)','t&&(t.place=c.current,N.set(t,{x:c.current.x,y:c.current.y,rotation:e.rotation}))',s);assert n==1,n
 return once(s,'return a(()=>{let e=l.current,n=s.current;','return a(()=>{window.playKit?.({box:s.current,stage:l.current,zoom:m,tween:N})},[]),a(()=>{let e=l.current,n=s.current;')
edit('j_-9UOQg*.mjs',play)
f=PUB/'playground/index.html';s=f.read_text();a=s.index('<div data-image="true"');b=s.index('<div data-image="true"',a+9);card=s[a:b]
c=s.index('Design System — components</div></div>')+len('Design System — components</div></div>')
f.write_text(s[:c]+card.replace('gridpe.webp','photo-lab.webp').replace('Grid.Pe — fintech concept',NOTE).replace('300px','260px')+s[c:])

# --- code: no editor, badge, shop or author links; the database already holds the right words, so nothing is swapped while reading it
def unwrap(s,name):
 while (i:=s.find('window.'+name+'('))>=0:
  k=i+len('window.'+name+'(');d=1;j=k
  while d:d+={'(':1,')':-1}.get(s[j],0);j+=1
  s=s[:i]+s[k:j-1]+s[j:]
 return s
edit('hu3yniggG.*.mjs',lambda s:unwrap(unwrap(s,'kageProjectContentText'),'kageRecord'))
edit('D8jD2HbSE.*.mjs',lambda s:unwrap(unwrap(s,'kageContentText'),'kageRecord'))
def main(s):
 i=s.index('EditorBar:t===void 0?');j=s.index(',adaptLayoutToTextDirection',i);s=s[:i]+'EditorBar:void 0'+s[j:]
 s=once(s,'O_&&a(()=>{b(document.getElementById(`__framer-badge-container`)','!1&&a(()=>{b(document.body')
 s=once(s,'https://nudge-folio.framer.website',HOME)
 s=re.sub(r'https://(?:buy\.polar\.sh|huehaus\.supply)/\w*','',s)
 s=re.sub(r'(?:Please report the following to the Framer team|If the issue persists, report this to the Framer team)? ?(?:via|at)? ?https://www\.framer\.com/\w*/?(?::)?','',s)
 return s.replace('BUY NUDGE','').replace('Please report the following to the Framer team via https://www.framer.com/contact/: ','').replace('Made in Framer','')
edit('script_main.*.mjs',main)
edit('framer.*.mjs',lambda s:re.sub(r'https://www\.framer\.com/(?:contact/|api/animation/)?',HOME+'/',s))
edit('HnCPznE0*.mjs',lambda s:re.sub(r'\s*Made with 🖤 for \[Framer\]\([^)]*\) by \[Harsh\]\([^)]*\)','',s))
edit('HoverForce*.mjs',lambda s:s.replace('More components at [Framer University](https://frameruni.link/cc).',''))
RING="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20'%3E%3Ccircle cx='10' cy='10' r='8' fill='none' stroke='%23000' stroke-width='3'/%3E%3C/svg%3E"
edit('ZJyVjyJQ0.*.mjs',lambda s:re.sub(r"url\('https://framerusercontent\.com/[^']*'\)",lambda _:'url("'+RING+'")',re.sub(r'https://api\.framer\.com/[\w/.-]*','',s)))
edit('InlineImageText.*.mjs',lambda s:s.replace('t.location.href.includes(`framer.com`)||',''))
edit('NSmPFk0d*.mjs',lambda s:s.replace('the Nudge portfolio','this portfolio'))
edit('-aDMgO5y*.mjs',lambda s:s.replace('NUDGE','BIRADHWAJ').replace('Nudge','this'))
for gone in ['3c5fc2471e3e-*.png','d98f391b33ec-*.jpg','PX9hIOIVM.*.mjs','*searchIndex*.json']:
 for d in (OLD,NEW):
  for f in d.glob(gone):f.unlink()

# --- the logo: public/assets/logo.svg takes the template mark's place in the menu, in the code and in every page alike
MARK=re.search(r'<path.*?/>',(PUB/'assets/logo.svg').read_text(),re.S)[0]
def logo(s):
 return re.sub(r'(<svg [^>]*viewBox=")0 0 50 25("[^>]*>)(.*?)</svg>',lambda m:m[1]+'0 0 64 64'+m[2]+'\n'+MARK.replace('<path','<path '+re.search(r'fill="[^"]*"',m[3])[0])+'\n</svg>',s,flags=re.S)
edit('Ql1sfNpaE.*.mjs',logo)

# --- pages
HANDOVER=re.compile(r'(<script[^>]*type="framer/handover"[^>]*>)(.*?)(</script>)',re.S)
def tidy(x):
 """Keeps only the values the page still points at; replaced ones were still being sent."""
 arr=json.loads(x[2]);new=[];at={}
 def go(i):
  if i<0:return i
  if i in at:return at[i]
  k=at[i]=len(new);new.append(None);v=arr[i];ref=lambda y:go(y) if isinstance(y,int) and not isinstance(y,bool) else y
  new[k]={a:ref(b) for a,b in v.items()} if isinstance(v,dict) else [ref(y) for y in v] if isinstance(v,list) else v
  return k
 go(0);return x[1]+json.dumps(new,ensure_ascii=False,separators=(',',':'))+x[3]
titles={p['image']:p['title'] for p in json.loads((ROOT/'content/portfolio.json').read_text())['projects']}
titles.update({'/assets/work/design-system-studio.webp':'System Studio','/assets/work/photo-lab.webp':'Photo Lab'})
def picture(m):
 src=re.search(r'\ssrc="([^"]*)"',m[0]);t=titles.get(src and src[1]);return re.sub(r'alt="[^"]*"','alt="'+t+' — project preview"',m[0]) if t else m[0]
def page(s):
 s=re.sub(r'<!-- (?:Made in|Published|Start of|End of)[^>]*-->\n?','',s)
 s=re.sub(r'\s*<meta name="(?:generator|framer-search-index|framer-search-index-fallback)"[^>]*>','',s)
 s=re.sub(r'<script>try\{if\(localStorage\.getItem\("__framer_force_showing_editorbar_since"\).*?</script>','',s,flags=re.S)
 i=s.find('<div id="__framer-badge-container"')
 if i>=0:
  d=0
  for x in re.finditer(r'<div\b|</div>',s[i:]):
   d+=1 if x[0]!='</div>' else -1
   if d==0:s=s[:i]+s[i+x.end():];break
 s=re.sub(r'<script src="/(?:kage-content|portfolio-content)\.js"></script>|<style id="kage-branding">.*?</style>','',s)
 s=s.replace('</head>','<script src="/playground-kit.js"></script></head>',1) if 'playground-kit' not in s else s
 s=re.sub(r'"/nudge/3c5fc2471e3e-[^"]*"','"/assets/favicon.png"',s);s=re.sub(r'"/nudge/d98f391b33ec-[^"]*"','"/assets/apple-touch-icon.png"',s);s=logo(s)
 s=re.sub(r'<img\b[^>]*>',picture,s);s=HANDOVER.sub(tidy,s)
 s=re.sub(r'content="/nudge/4a513023a03e-[^"]*"','content="/assets/share.jpg"',s)
 s=re.sub(r'(<meta [^>]*(?:og:url|og:image|twitter:image)" content=")/',r'\1'+HOME+'/',s)
 return re.sub(r'(rel="canonical" href=")/',r'\1'+HOME+'/',s)
pages=[ROOT/'index.html']
for f in list(PUB.glob('**/index.html')):
 if 'http-equiv="refresh"' in f.read_text():   # addresses that only the template's demo had
  f.unlink();d=f.parent
  while d!=PUB and not any(d.iterdir()):d.rmdir();d=d.parent
 else:pages.append(f)
(ROOT/'content/redirects.json').write_text('{}')
f=ROOT/'vercel.json';v=json.loads(f.read_text());v['redirects']=[];f.write_text(json.dumps(v,indent=2))
for f in pages:f.write_text(page(f.read_text()))
(PUB/'portfolio-content.js').unlink()   # only the steps before this one need it

# --- names in addresses
NAMES=[('/nudge/','/site/'),('/nudge-cms.js','/site-data.js'),('/nudge-config.js','/site-config.js'),('/nudge-contact.js','/contact-form.js'),('/kage-refinements.css','/refinements.css'),('.framercms','.data'),('/framer.Bi3K3xOo','/runtime.Bi3K3xOo'),('kage-name-fit','name-fit')]
NEW.mkdir(exist_ok=True)
for f in list(OLD.iterdir()):shutil.move(str(f),str(NEW/f.name.replace('.framercms','.data').replace('framer.Bi3K3xOo','runtime.Bi3K3xOo')))
OLD.rmdir()
for f in [*pages,*NEW.glob('*.mjs')]:
 s=f.read_text()
 for a,b in NAMES:s=s.replace(a,b)
 f.write_text(re.sub(r'\n?//# sourceMappingURL=\S*','',s))

# --- the check: none of it is left
left=[]
for f in [*pages,*NEW.glob('*.mjs'),*NEW.glob('*.data'),*[f for f in PUB.glob('*.js') if f.name not in ('app.js','v2_app.js')],*PUB.glob('*.css')]:
 s=f.read_text(errors='ignore')
 for w in ['0 0 50 25','3c5fc2471e3e','d98f391b33ec','nudge','framerusercontent','framer.com','framer.link','frameruni','polar.sh','huehaus','harsh.works','harshupadhyay','herapist','meridian','homestead','stylebook','kage','framercms','Made in Framer']:
  if re.search(r'(?<!pac)'+re.escape(w.lower()),s.lower()):left.append((str(f.relative_to(ROOT)),w,s.lower().count(w.lower())))
print('Clean.' if not left else 'LEFT: '+'\n'.join(map(str,left)))
