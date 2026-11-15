"""Apply Kage's existing portfolio content without altering layout or motion rules."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import json,re
ROOT=Path(__file__).resolve().parents[1]
projects=[
 ('meridian-health','Meridian Health','Grid.Pe','gridpe.webp','Doorstep cash withdrawal, taken from problem definition to a shipped mobile product.',7),
 ('stylebook','StyleBook','eSIM CRM','esim-crm.webp','Carrier-scale eSIM operations: CRM, billing and analytics made legible without losing the power.',6),
 ('homestead','Homestead','System Studio','design-system-studio.webp','182 tokens, 18 primitives. A living token pipeline designers and engineers both read from.',7),
 ('north-light','North Light','Design System','design-system.webp','Components and foundations built to stay usable as the team and the surface area grew.',6),
]
class Images(HTMLParser):
 def __init__(self):super().__init__();self.items=[]
 def handle_starttag(self,tag,attrs):
  if tag=='img':self.items.append(dict(attrs))
manifest=json.loads((ROOT/'reference/manifest.json').read_text())
tags={'Healthcare':'Fintech','Workflow Design':'Mobile App','Workflow design':'Mobile App','SaaS':'Telecom','Transformation':'Enterprise CRM','Proptech':'Developer Tools','PropTech':'Developer Tools','0 -> 1':'Design Tokens','Strategy':'UI Systems','Enterprise':'Component Library'}
asset_names={}; replacements={
 '/nudge/7a7ab3548fad-5D0eDc95VXdjgoSNI5fR7NpyX0k.jpg':'/downloads/Biradhwaj-Senapati-Resume.pdf',
 "Bejamin's Resume":'Biradhwaj-Senapati-Resume.pdf',
 'Hello@BIRADHWAJdesigns.com':'biradhwajsenapati@gmail.com',
 'Hello@BEJAMANdesigns.com':'biradhwajsenapati@gmail.com',
 'Hello@Bejamandesigns.com':'biradhwajsenapati@gmail.com',
 'Hello@selenadesigns.com':'biradhwajsenapati@gmail.com',
 '+123456789':'+918787311620',
 'Currently at Meridian Health':'Currently at Wozku',
 'Previously at Searchless AI':'Previously at Glowingbud (Telna)',
 'Bejaman':'Biradhwaj','BEJAMAN':'BIRADHWAJ','bejaman':'biradhwaj',
 'Chicago, IL':'Bengaluru, KA','CHICAGO, IL':'BENGALURU, KA',
 'in Chicago':'in Bengaluru','Nudge - Premium Portfolio Template':'Biradhwaj Senapati | Product Designer',
 'When therapists spend less time clicking, they have more time for patients.':projects[0][4],
 "From 'I hate this system' to 'Can we show other salons?":projects[1][4],
 "Helping first-time homebuyers actually understand what they're looking at.":projects[2][4],
 "Getting seven stakeholders to agree on what they're actually building.":projects[3][4],
}
for slug,old,title,file,description,count in projects:
 replacements[old]=title
 replacements[old+'g']=title
 parser=Images();parser.feed((ROOT/'reference/source'/f'case-study--{slug}.html').read_text())
 for img in parser.items[:count]:
  name=urlsplit(img['src']).path.rsplit('/',1)[-1]
  asset_names[name]='/assets/work/'+file
  if img.get('alt'):replacements[img['alt']]=title+' project preview'
asset_names['M2iKrRxfHsXjyXQCMHtRP56IA.png']='/assets/work/portrait.webp'
asset_names['O9xt0wGigYzX3kxKzDZ20639Y.jpg']='/assets/work/portrait.webp'
asset_names['tEtevi8JenLoBT4YdyPpWydOJg.png']='/assets/work/portrait.webp'
for remote,local in manifest['assets'].items():
 name=urlsplit(remote).path.rsplit('/',1)[-1]
 if name in asset_names:
  replacements[remote]=asset_names[name]
  replacements[local]=asset_names[name]
# Match unlisted query variants found in binary CMS image metadata, too.
image_pattern=r'(?:https://framerusercontent\.com/images/|/nudge/(?:[a-f0-9]{12}-)?)(?:'+ '|'.join(re.escape(x) for x in asset_names)+r')(?:\?[^\s"\x27`<>\\)]*)?'
pairs=sorted(replacements.items(),key=lambda p:-len(p[0]))
def transform(s):
 s=re.sub(image_pattern,lambda m:asset_names[urlsplit(m[0]).path.rsplit('/',1)[-1].split('-',1)[-1]] if urlsplit(m[0]).path.rsplit('/',1)[-1] not in asset_names else asset_names[urlsplit(m[0]).path.rsplit('/',1)[-1]],s)
 for old,new in pairs:s=s.replace(old,new)
 return s
# Decode CMS strings before parsing them, preserving the binary byte offsets.
js='''// Content-only overrides for Framer CMS records. Layout and animation remain original.
(() => {
  const replacements = REPLACEMENTS;
  const imageNames = IMAGES;
  const projectTags = TAGS;
  const pattern = new RegExp(PATTERN, 'g');
  window.kageContentText = value => {
    let text = value.replace(pattern, url => {
      const name = url.split('?')[0].split('/').pop().replace(/^[a-f0-9]{12}-/, '');
      return imageNames[name] || url;
    });
    for (const [from, to] of replacements) text = text.split(from).join(to);
    return text;
  };
  window.kageProjectContentText = value => projectTags[value] || window.kageContentText(value);
})();
'''.replace('REPLACEMENTS',json.dumps(pairs)).replace('IMAGES',json.dumps(asset_names)).replace('TAGS',json.dumps(tags)).replace('PATTERN',json.dumps(image_pattern))
(ROOT/'public/kage-content.js').write_text(js)
files=[ROOT/'index.html',*(ROOT/'public').glob('**/index.html'),*(ROOT/'public/nudge').glob('*.mjs')]
for p in files:
 s=p.read_text()
 if p.suffix=='.html' and 'data-framer' not in s:continue
 s=transform(s)
 if p.suffix=='.html' and (p==ROOT/'index.html' or 'case-study' in p.parts):
  import html
  for old,new in tags.items():
   s=s.replace('>'+html.escape(old,quote=False)+'<','>'+new+'<')
   s=s.replace(json.dumps(old),json.dumps(new))
 if p.suffix=='.mjs':
  for old,new in tags.items():
   s=re.sub(r'((?:rTmzt9Hxo|NxZK0Ti0n|cUyzKucce):)`'+re.escape(old)+'`', lambda m:m[1]+'`'+new+'`',s)
  if p.name.startswith('hu3yniggG.'):
   s=s.replace('window.kageContentText(this.decoder.decode(t))','window.kageProjectContentText(this.decoder.decode(t))')
 if p==ROOT/'public/about/index.html':
  anchors={'Bio':'mainbio','Story':'my-story','Work':'work'}
  def restore_anchor(m):
   a=m[0]
   for label,anchor in anchors.items():
    if '>'+label+'</p>' in a:a=a.replace('href="/about"','href="/about#'+anchor+'"')
   return a
  s=re.sub(r'<a\b[^>]*>.*?</a>',restore_anchor,s,flags=re.S)
 s=s.replace('location:`Canada/Pacific`','location:`Asia/Kolkata`')
 if p.suffix=='.html' and '/kage-content.js' not in s:
  s=s.replace('</head>','<script src="/kage-content.js"></script></head>')
 if p.suffix=='.html' and 'id="kage-branding"' not in s:
  s=s.replace('</head>','<style id="kage-branding">#__framer-badge-container{display:none!important}</style></head>')
 if p.suffix=='.html' and 'id="kage-name-fit"' not in s:
  s=s.replace('</head>','<style id="kage-name-fit">@media(max-width:809px){.framer-tdbbdt h1{font-size:min(80px,calc((100vw - 100px)/4.65))!important}}</style></head>')
 if p.suffix=='.html' and '/kage-refinements.css' not in s:
  s=s.replace('</head>','<link rel="stylesheet" href="/kage-refinements.css"></head>')
 if p.suffix=='.mjs':
  s=s.replace('return this.decoder.decode(t)', 'return window.kageContentText(this.decoder.decode(t))')
  if p.name.startswith('hu3yniggG.'):
   s=s.replace('window.kageContentText(this.decoder.decode(t))','window.kageProjectContentText(this.decoder.decode(t))')
  # Disable only the template purchase button through its existing visibility prop.
  s=re.sub(r'(text:`BUY NUDGE`,textColor:`[^`]*`,visible:)!0',r'\1!1',s)
 p.write_text(s)
print('Applied Biradhwaj profile and four existing Kage projects.')
