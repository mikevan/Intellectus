"""Render canonical Markdown sources to a static site using Python 3."""
from pathlib import Path
import html, re, shutil, runpy
import json
import posixpath
from urllib.parse import quote, unquote, urlsplit
root=Path(__file__).resolve().parent.parent
src=root/"ArchitectureRepository/ProjectDocumentation"
runpy.run_path(str(root / 'scripts' / 'check-evidence.py'), run_name='__main__')
site=root/"public"
site.mkdir(parents=True,exist_ok=True)
# Serve the exact replay sources as readable text alongside the audit.
for script in ("baseline_1_1.py", "trace_1_1.mjs", "protocol_1_3.py"):
    shutil.copyfile(root.parent / "Understanding" / "scripts" / script, site / (script + ".txt"))
docs={}
for p in sorted(src.glob("*.md")):
    first,body=p.read_text(encoding="utf-8").split("\n",1)
    docs[p.stem]=(first.removeprefix("# "),body.strip())
for p in src.iterdir():
    if p.suffix == ".csv":
        shutil.copy2(p,site/p.name)
    elif p.suffix == ".svg":
        theme = (src/"theme/theme.css").read_text()
        chart = (src/"theme/charts.css").read_text()
        svg = re.sub(r"<style>.*?</style>", "", p.read_text(), flags=re.S)
        pos = svg.index(">") + 1
        (site/p.name).write_text(svg[:pos]+"<style>"+theme+chart+"</style>"+svg[pos:], encoding="utf-8")
shutil.copytree(src/"theme",site/"theme",dirs_exist_ok=True,ignore=shutil.ignore_patterns("home.html", "experiment.js", "flow.inc", "consent.inc"))
architecture_figure = (src/'theme/flow.inc').read_text(encoding='utf-8')
def inline(s):
    s=html.escape(s)
    s=re.sub(r"\*\*(.+?)\*\*",r"<strong>\1</strong>",s)
    s=re.sub(r"`([^`]+)`",r"<code>\1</code>",s)
    def link(m):
        label,href=m.groups()
        if re.fullmatch(r'theme/architecture/[a-z-]+\.svg', href):
            return architecture_figure.format(href=href, label=label)
        if href.endswith(".svg"):return f'<figure><img src="{href}" alt="{label}"/><figcaption>{label}</figcaption></figure>'
        return f'<a href="{href}">{label}</a>'
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,s)
def render(body):
    out=[];lines=body.splitlines();i=0
    while i<len(lines):
        l=lines[i];i+=1
        if not l.strip():continue
        if l.startswith(('~~~','```')):
            fence = l[:3]
            code = []
            while i < len(lines) and lines[i].strip() != fence:
                code.append(lines[i])
                i += 1
            if i == len(lines):
                raise ValueError("Unclosed code fence")
            i += 1
            out.append("<pre><code>" + html.escape("\n".join(code)) + "</code></pre>")
        elif l.startswith("#"):
            n=len(l)-len(l.lstrip("#"));n=max(2,min(n,6))
            heading=l.lstrip("# ")
            anchor=re.search(r" \{#([a-zA-Z][a-zA-Z0-9_-]*)\}$",heading)
            attribute=f' id="{anchor.group(1)}"' if anchor else ""
            if anchor: heading=heading[:anchor.start()]
            out.append(f"<h{n}{attribute}>{inline(heading)}</h{n}>")
        elif l.startswith("|"):
            rows=[l]
            while i<len(lines) and lines[i].startswith("|"):rows.append(lines[i]);i+=1
            out.append('<div class="table-wrap"><table>')
            for j,row in enumerate(rows):
                cells=[c.strip() for c in row.strip("|").split("|")]
                if all(re.fullmatch(r'[:\- ]+',c) for c in cells):continue
                tag="th" if j==0 else "td";out.append("<tr>"+"".join(f"<{tag}>{inline(c)}</{tag}>" for c in cells)+"</tr>")
            out.append("</table></div>")
        elif re.match(r'^(- |\d+\. )',l):
            ordered=not l.startswith("- ");tag="ol" if ordered else "ul";out.append(f"<{tag}>")
            while True:
                out.append("<li>"+inline(re.sub(r'^(- |\d+\. )','',l))+"</li>")
                if i>=len(lines) or not re.match(r'^\d+\. ' if ordered else r'^- ',lines[i]):break
                l=lines[i];i+=1
            out.append(f"</{tag}>")
        else:
            x=inline(l);out.append(x if x.startswith("<figure>") else "<p>"+x+"</p>")
    return "\n".join(out)
groups = {
    "Home": "index vision",
    "Why Intellectus?": "model-benefits",
    "Getting Started": "get-started downloads portability experiment-setup experiment-setup-windows experiment-setup-mac-linux",
    "Architecture": "architecture service-reference semantic-model experiential-memory models",
    "Ethics": "ethics",
    "Research": "research high-stakes research-plan archive",
    "Documentation": "documentation user-guide developer-guide projects runtime colibri-setup glossary",
    "Contribute": "community Intellectus_Ethical_Understanding_WBS development-standards standards charter",
}
# Keep technical references out of the primary navigation.
collections = {
    "Research": "archive engineering-results engineering-protocols investigations foundations rt-1 equivalence workflows analytics testing testing-evidence experiment-runs program-comparison inventory examples round-trip semantic-first",
    "Documentation": "projects understanding complexity witness deeptest untangleit keepsafe madt linguistic colibri-windows colibri-mac-linux",
}
repo = 'https://github.com/mikevan/Intellectus'
archive = site / "ArchitectureRepository"
shutil.copytree(root / "ArchitectureRepository", archive, dirs_exist_ok=True)
def archive_browser():
    categories = {}
    originals = root / 'ArchitectureRepository'
    for p in sorted(originals.rglob('*')):
        rel = p.relative_to(originals)
        if not p.is_file() or rel.parts[0] == 'ProjectDocumentation':
            continue
        if rel.parts[0] == 'architecture' and p.name.startswith('ADR-'):
            continue
        category = rel.parts[0].capitalize() if len(rel.parts)>1 else 'Overview'
        name = p.name
        if p.suffix == '.md':
            first = p.read_text(encoding='utf-8-sig').strip().splitlines()
            if first and first[0].startswith('# '):
                name = first[0][2:]
        categories.setdefault(category, []).append(
            f'<li><a href="ArchitectureRepository/{quote(rel.as_posix())}">{html.escape(name)}</a>'
            f'<span>{html.escape(rel.as_posix())}</span></li>')
    sections = ''.join(
        f'<details><summary>{name} <span>({len(rows)})</span></summary><ul>{"".join(rows)}</ul></details>'
        for name,rows in sorted(categories.items()))
    return ('<label>Filter by title, file or folder<input type="search" id="filter"></label>'
            '<div id="matches" role="status"></div><div id="files">'+sections+'</div>')

docs['archive']=('Research archive','Read the [engineering findings](engineering-results.md) and [protocols](engineering-protocols.md) or search the source files and data. Start with the [translation results](rt-1.md), the [inventory study](round-trip.md) or the [interaction studies](investigations.md).')
groups={k:v.split() for k,v in groups.items()}
section={s:k for k,slugs in groups.items() for s in slugs}
# WBS deliverables are reached through the work package table.
wbs = 'Intellectus_Ethical_Understanding_WBS'
deliverables = {slug for slug in docs if slug.startswith('Intellectus_Ethical_Understanding_') and slug != wbs}
section.update(dict.fromkeys(deliverables, 'Research'))
subpages = {}
for group, names in collections.items():
    items = names.split()
    for name in items[1:]:
        section[name] = group
        subpages[name] = items
assert set(section)==set(docs), set(section)^set(docs)
(site/'style.css').write_text('@import url("theme/theme.css");\n@import url("theme/layout.css");\n@import url("theme/components.css");\n@import url("theme/charts.css");\n')
def pilot_results():
    """Build the comparison from the archived observations, without rerunning the pilot."""
    evidence = archive / 'evidence/phase-I/pilot-56348eb740814dcfbd66090989adcf46.json'
    subjects = json.loads(evidence.read_text(encoding='utf-8'))['subjects']
    names = ['branch', 'iteration', 'direct', 'lookup', 'shift', 'late']
    if [s['name'] for s in subjects] != names:
        raise ValueError('Check the archived pilot column order')
    labels = ['Branch (Python)', 'Loop (Python)', 'Expression (TS)', 'Lookup (TS)', 'Shift (TS)', 'Late (TS)']
    outputs = [{tuple(r['input']): r['outcome']['value'] for r in s['actual']['rows']} for s in subjects]
    discovery = {tuple(r['input']) for r in subjects[0]['initial']['rows']}
    controls = '<div class="compare-tools" hidden><label for="sample">Show inputs</label><select id="sample"><option value="all">All ten</option><option value="observed">Discovery only</option><option value="held">Held out</option></select></div>'
    rows = []
    for pair in outputs[0]:
        stage = 'observed' if pair in discovery else 'held'
        values = [col[pair] for col in outputs]
        cells = ''.join(f'<td>{html.escape(v) if v == values[0] else "<strong>"+html.escape(v)+"*</strong>"}</td>' for v in values)
        rows.append(f'<tr data-stage="{stage}"><th scope="row">({", ".join(pair)})</th>{cells}</tr>')
    headings = ''.join(f'<th scope="col">{name}</th>' for name in ['Input (a, b)']+labels)
    return (controls+'<div class="table-wrap" tabindex="0" role="region" aria-label="Recorded observations"><table id="pilot">'
            '<caption>Outputs by input pair. An asterisk marks a difference from the Python branch. TS means TypeScript.</caption>'
            f'<thead><tr>{headings}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
            '<p id="comparison" aria-live="polite"></p>')

def build_experiment():
    from zipfile import ZipFile
    with ZipFile(archive / 'evidence/high-stakes/high-stakes-v1.zip') as z:
        decisions = json.loads(z.read('recorded/actual.json'))
        if decisions != json.loads(z.read('expected.json')):
            raise ValueError('High-stakes policy results differ from expectations')
    decisions = {k:v for k,v in decisions.items() if k.startswith('meal-')}
    script = (src/'theme/experiment.js').read_text(encoding='utf-8')
    (site/'experiment.js').write_text(script.replace('FOCUS_DATA', json.dumps(decisions)), encoding='utf-8')

build_experiment()
home=(src/'theme/home.html').read_text(encoding='utf-8')
search=[]
def link(s,label,current):
    attr=' aria-current="page"' if current else ''
    return f'<a href="{s}.html"{attr}>{html.escape(label)}</a>'

def shell(slug,title,content,description):
    demo = '<link rel="stylesheet" href="theme/home.css"><script defer src="experiment.js"></script>' if slug == 'index' else ''
    if slug == 'model-benefits':
        # Ship the state selectors with their markup, even when shared CSS is cached.
        demo = '<style>' + (src/'theme/consent.css').read_text(encoding='utf-8') + '</style>'
    group=section[slug]
    nav=''.join(link(items[0],key,key==group) for key,items in groups.items())
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{'Intellectus | Ethical reasoning in AI' if slug=='index' else html.escape(title)+' | Intellectus'}</title><meta name="description" content="{html.escape(description)}">
<link rel="stylesheet" href="style.css">{demo}<script defer src="theme/site.js"></script></head>
<body><header><a href="#content" class="skip">Skip to content</a>
<div class="wrap mast"><a href="index.html" class="brand"><img src="theme/intellectus.png" alt="">INTELLECTUS</a>
<div class="tools"><a href="{repo}">GitHub</a><button id="open" aria-label="Search documentation">Search</button><button id="mode" aria-label="Switch color theme">Theme</button></div></div>
<nav aria-label="Main"><div class="wrap">{nav}</div></nav>
<dialog aria-label="Site search"><form method="dialog"><label>Search Intellectus<input id="query" type="search" autofocus></label><button>Close</button></form><div id="results" aria-live="polite"></div></dialog></header>
<main id="content">{content}</main>
<footer><div class="wrap"><b>Intellectus</b><a href="vision.html">Project goals</a><a href="archive.html">Archive</a><a href="charter.html">Charter</a><a href="glossary.html">Glossary</a><a href="community.html">Contribute</a><a href="{repo}">Source</a></div></footer></body></html>'''

for slug,(title,body) in docs.items():
    content=render(body) if slug!='index' else home
    if slug == 'model-benefits':
        content=content.replace('<p>{{CONSENT_COMPARISON}}</p>',(src/'theme/consent.inc').read_text(encoding='utf-8'))
    if slug == 'Intellectus_Ethical_Understanding_WBS':
        content = '<p><a href="Intellectus_Ethical_Understanding_Tracker.csv" download>Download the planning tracker (CSV)</a></p>' + content
    if slug == 'equivalence':
        content=content.replace('<p>{{PILOT_RESULTS}}</p>',pilot_results())
    plain=html.unescape(re.sub(r'<[^>]+>', ' ',content))
    plain=' '.join(plain.split())
    if slug=='index':
        plain=plain.removeprefix('Intellectus ').strip()
    search.append([slug+'.html',title,plain])
    if slug!='index':
        group=section[slug]
        items=subpages.get(slug, groups[group])
        siblings=''.join(link(s,docs[s][0],s==slug) for s in items)
        if slug in ('archive','projects'):
            siblings+='<strong>References</strong>'+''.join(link(s,docs[s][0],False) for s in collections[group].split()[1:])
        if slug=='archive':
            content+=archive_browser()
        toc=[]
        def heading(m):
            anchor=m[1] or f'section-{len(toc)+1}'
            toc.append(f'<a href="#{anchor}">{m[2]}</a>')
            return f'<h2 id="{anchor}">{m[2]}</h2>'
        content=re.sub(r'<h2(?: id="([^"]+)")?>([^<]+)</h2>',heading,content)
        if len(toc)>2:
            siblings+='<strong>On this page</strong>'+''.join(toc)
        if slug in deliverables:
            package = title.split()[1]
            target = {'8': 'console', '9': 'journal', '10': 'learning', '11': 'enforcement', '12': 'learning', '1': 'foundation', '2': 'composition', '3': 'causal', '4': 'simulation', '5': 'design', '6': 'actors', '7': 'ethics'}[package.split('.')[0]]
            if package in ('9.6b', '11.4', '12.3', '12.4'):
                target = 'release'
            elif package in ('9.0.6', '9.0.7', '9.0.8', '9.0.9', '9.6a', '9.7'):
                target = 'comparison'
            elif package in ('9.1', '9.2', '9.3', '9.4', '9.5'):
                target = 'enforcement'
            elif package == '11.3':
                target = 'learning'
            paging=f'<a href="research.html">Research findings</a><a href="{wbs}.html#{target}">Work package</a>'
        else:
            i=items.index(slug)
            paging=''.join(link(items[j],arrow+docs[items[j]][0],False) for j,arrow in [(i-1,'Previous '),(i+1,'Next ')] if 0<=j<len(items))
        content=f'''<div class="wrap reader"><aside><details open><summary>{group}</summary>{siblings}</details></aside>
        <article><div class="label"><a href="index.html">Home</a> / <a href="{groups[group][0]}.html">{group}</a></div>
        <h1>{html.escape(title)}</h1>{content}<div class="paging">{paging}</div></article></div>'''
    (site/(slug+'.html')).write_text(shell(slug,title,content,plain[:165]),encoding='utf-8')

# Render and publish the dedicated Devil's Advocate section.
runpy.run_path(str(root / 'scripts' / 'build-da.py'), run_name='__main__')

# Render and publish the research advocate section.
runpy.run_path(str(root / 'scripts' / 'build-advocate.py'), run_name='__main__')

# Give every Markdown record a readable view alongside its unmodified source.
# Only site-owned HTML is rewritten. Evidence files keep their original bytes.

def relative_page(path, href):
    from_root = href.startswith(('https://mikevan.github.io/Intellectus/', repo+'/blob/main/site/'))
    href = href.removeprefix(repo+'/blob/main/site/')
    if href.startswith('https://mikevan.github.io/Intellectus/'):
        href = href.split('/Intellectus/',1)[1]
    parts = urlsplit(href)
    if parts.scheme or parts.netloc or not parts.path:
        return href
    target = unquote(parts.path)
    if target.startswith('ArchitectureRepository/architecture/ADR-'):
        return repo+'/blob/main/site/'+target
    if 'ProjectDocumentation/' in target and Path(target).stem in docs:
        target = Path(target).stem+'.html'
        from_root = True
    if from_root or target.startswith('ArchitectureRepository/'):
        target = posixpath.relpath(target,path.parent.relative_to(site).as_posix())
    if 'Understanding/research/knowledge/' in target:
        suffix = target.split('Understanding/',1)[1]
        return repo+('/tree/' if suffix.endswith('/') else '/blob/')+'main/Understanding/'+suffix
    if target.endswith('.md'):
        target = target[:-3]+'.html'
    return parts._replace(path=quote(target)).geturl()

pages = list(site.glob('*.html')) + list((site/'research').glob('*/index.html'))
for source in sorted((root/'ArchitectureRepository').rglob('*.md')):
    rel = source.relative_to(root/'ArchitectureRepository')
    path = (archive/rel).with_suffix('.html')
    prefix = '../' * len(path.parent.relative_to(site).parts)
    if source.parent == src:
        # Documentation lives at the site root, with one canonical URL per page.
        continue
    text = source.read_text(encoding='utf-8-sig').strip()
    first,_,rest = text.partition('\n')
    title = first[2:].strip() if first.startswith('# ') else source.stem
    body = render(rest if first.startswith('# ') else text)
    if not source.name.startswith('ADR-'):
        search.append([path.relative_to(site).as_posix(),title,re.sub(r'<[^>]+>',' ',body)])
    chrome = shell('archive',title,'<!--record-->',title)
    chrome = re.sub(r'(href|src)="(?![a-zA-Z]+:|/|#)',lambda m:m[0]+prefix,chrome)
    content = (f'<article class="wrap report"><div class="label"><a href="{prefix}archive.html">Research archive</a> / {html.escape(rel.parent.as_posix())}</div>'
               f'<h1>{html.escape(title)}</h1>{body}</article>')
    path.write_text(chrome.replace('<!--record-->',content),encoding='utf-8')
    pages.append(path)

for path in pages:
    def rewrite(match):
        href = html.unescape(match[1])
        return 'href="'+html.escape(relative_page(path,href))+'"'
    page = re.sub(r'href="([^"]+)"',rewrite,path.read_text(encoding='utf-8'))
    path.write_text(page,encoding='utf-8')
(site/'search.js').write_text('const pages = '+json.dumps(search)+';',encoding='utf-8')
