"""Reproduce the public Nudge publication with local assets and original runtime."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin, urlsplit
from concurrent.futures import ThreadPoolExecutor
import re, hashlib, json, time, html

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://nudge-folio.framer.website'
OUT = ROOT / 'public' / 'nudge'
OUT.mkdir(parents=True, exist_ok=True)
CACHE = ROOT / 'reference' / 'source'
CACHE.mkdir(parents=True, exist_ok=True)

def fetch(url):
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={'User-Agent':'Mozilla/5.0'}), timeout=60) as r:
                return r.read()
        except Exception:
            if attempt == 2: raise
            time.sleep(1)

def local(url):
    name = urlsplit(url).path.rsplit('/',1)[-1] or 'asset'
    return '/nudge/' + ('' if name.endswith('.mjs') else hashlib.sha256(url.encode()).hexdigest()[:12] + '-') + name

absolute = re.compile(r'https://(?:framerusercontent\.com|fonts\.gstatic\.com)/[^\s<>"\'`\\)]+')
relative = re.compile(r'''["'`]([^"'`\s]+\.(?:mjs|js|css|json)(?:\?[^"'`\s]*)?)["'`]''')

def normalize(text):
    # Framer CMS uses module URLs as bases, not downloadable JavaScript assets.
    pattern = r"new URL\([`\"']([^`\"']+)[`\"'],[`\"'](https://framerusercontent\.com/[^`\"']+)[`\"']\)\.href\.replace\([`\"']/modules/[`\"'],[`\"']/cms/[`\"']\)"
    return re.sub(pattern, lambda m: json.dumps(urljoin(m[2],m[1]).replace('/modules/','/cms/')), text)

def refs(text, base):
    text = normalize(text)
    result = {html.unescape(u) for u in absolute.findall(text)}
    if base.endswith(('.mjs','.js','.css')):
        result.update(urljoin(base, u) for u in relative.findall(text))
    return {u for u in result if urlsplit(u).hostname in ('framerusercontent.com','fonts.gstatic.com')}

sitemap = fetch(ORIGIN + '/sitemap.xml').decode()
routes = [urlsplit(u).path for u in re.findall(r'<loc>(.*?)</loc>', sitemap)]
pages = {}
with ThreadPoolExecutor(max_workers=8) as pool:
    for route, data in zip(routes, pool.map(lambda r:fetch(ORIGIN+r), routes)):
        pages[route] = data.decode()
        (CACHE / (route.strip('/').replace('/','--') or 'home')).with_suffix('.html').write_bytes(data)
print('Fetched',len(pages),'pages',flush=True)
assets = {}; failed = set(); pending = set().union(*(refs(t,ORIGIN+r) for r,t in pages.items()))
while pending:
    batch = sorted(pending - assets.keys() - failed)
    if not batch: break
    pending = set()
    def get(u):
        cache = CACHE / (hashlib.sha256(u.encode()).hexdigest()[:12] + '-' + urlsplit(u).path.rsplit('/',1)[-1])
        try:
            data = cache.read_bytes() if cache.exists() else fetch(u)
        except Exception as e:
            print('Unavailable:', u, str(e), flush=True)
            return u, None
        cache.write_bytes(data)
        return u, data
    with ThreadPoolExecutor(max_workers=12) as pool:
        for url, data in pool.map(get, batch):
            if data is None:
                failed.add(url)
                continue
            assets[url] = data
            if urlsplit(url).path.endswith(('.mjs','.js','.css','.json','.svg')):
                pending.update(refs(data.decode(),url))
    print('Assets:',len(assets),'next:',len(pending-assets.keys()),flush=True)

def rewrite(text, base):
    text = normalize(text)
    text = absolute.sub(lambda m:local(html.unescape(m[0])) if html.unescape(m[0]) in assets else m[0], text)
    if base.endswith(('.mjs','.js','.css')):
        text = relative.sub(lambda m:m[0].replace(m[1],local(urljoin(base,m[1]))) if urljoin(base,m[1]) in assets else m[0],text)
    if base.endswith(('.mjs','.js')):
        text = re.sub(r'[\"\'`](/nudge/[^\"\'`]+\.framercms)[\"\'`]', lambda m: 'new URL(' + json.dumps(m[1]) + ',import.meta.url).href', text)
    return text

for url,data in assets.items():
    if urlsplit(url).path.endswith(('.mjs','.js','.css','.json','.svg')):
        data = rewrite(data.decode(),url).encode()
    (ROOT/'public'/local(url).lstrip('/')).write_bytes(data)

for route, text in pages.items():
    text = rewrite(text,ORIGIN+route)
    # Relative Framer links are root-relative, independent of trailing slash URLs.
    text = re.sub(r'''(href=["'])(\.\.?/[^"']*)(["'])''', lambda m:m[1]+urljoin(ORIGIN+route,m[2]).removeprefix(ORIGIN)+m[3],text)
    text = text.replace(ORIGIN,'')
    # Publication analytics must not count visits to this local replica.
    text = re.sub(r'<script[^>]+src="https://events\.framer\.com/[^>]*></script>','',text)
    text = text.replace('</head>', '<script src="/nudge-cms.js"></script><script src="/nudge-config.js"></script><script src="/nudge-contact.js"></script></head>')
    target = ROOT/'index.html' if route == '/' else ROOT/'public'/route.strip('/')/'index.html'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(text)
(ROOT/'reference'/'manifest.json').write_text(json.dumps({'origin':ORIGIN,'routes':routes,'assets':{u:local(u) for u in assets}},indent=2))
print('Finished:',len(routes),'routes and',len(assets),'local assets',flush=True)

# Reapply the local portfolio content after refreshing the original publication.
import subprocess, sys
subprocess.run([sys.executable, str(ROOT/'scripts/personalize-nudge.py')], check=True)

# Rebuild verified content from the refreshed personalized publication.
import shutil
shutil.rmtree(ROOT/"reference/content-baseline", ignore_errors=True)
subprocess.run([sys.executable, str(ROOT/"scripts/compile-content.py")], check=True)
