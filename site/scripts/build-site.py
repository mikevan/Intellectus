"""Render canonical Markdown sources to a static site using Python 3."""
from pathlib import Path
import html, re, shutil, runpy
import json
import posixpath
from urllib.parse import quote, unquote, urlsplit
root=Path(__file__).resolve().parent.parent
src=root/"ArchitectureRepository/ProjectDocumentation"
site=root/"public"
site.mkdir(parents=True,exist_ok=True)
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
shutil.copytree(src/"theme",site/"theme",dirs_exist_ok=True,ignore=shutil.ignore_patterns("home.html"))
def inline(s):
    s=html.escape(s)
    s=re.sub(r"\*\*(.+?)\*\*",r"<strong>\1</strong>",s)
    s=re.sub(r"`([^`]+)`",r"<code>\1</code>",s)
    def link(m):
        label,href=m.groups()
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
    "Overview": "index vision",
    "Get started": "get-started examples round-trip semantic-first portability experiment-setup experiment-setup-windows experiment-setup-mac-linux experiment-runs",
    "Architecture": "architecture semantic-model models",
    "Software": "projects understanding complexity witness deeptest untangleit keepsafe madt runtime linguistic colibri-setup colibri-windows colibri-mac-linux downloads",
    "Research": "research investigations foundations rt-1 analytics testing testing-evidence archive",
    "Documentation": "documentation user-guide developer-guide glossary standards",
    "Community": "community charter",
}
repo = 'https://github.com/mikevan/Intellectus'
components = {
    'understanding': ('Understanding','Understanding','Retain the evidence behind a claim','Understanding records concepts, observations and revisions. The Python and TypeScript adapters encode a restricted set of functions into a common intermediate representation. The journal and query interfaces let an investigator revisit evidence after an adapter stops.','A fingerprint can establish structural agreement in the encoded fragment. It cannot establish a shared purpose. Inspect RT-1 and its unoptimized control RT-3.'),
    'runtime': ('Intellectus Runtime','IntellectusRuntime','Run an investigation','The Node bridge calls the language adapters. The Java prototypes use Karaf and OSGi to discover providers and test their lifecycles.','RT-1 uses the direct bridge. RT-2 uses services and a separate snapshot store. Coordinating arbitrary investigations remains research.'),
    'linguistic': ('Linguistic adapters','Understanding/src/adapters','Move between source and evidence','Adapters identify supported language constructs and encode their structure. The round-trip experiments pair these encoders with restricted renderers.','The RT-1 renderer handles integer decision trees. Unknown constructs require separate qualification.'),
    'complexity': ('Complexity','complexity','Measure a structural change','The scorer walks a syntax tree and measures cyclomatic complexity, Campbell cognitive complexity and MBCC for each function.','RT-1 removes duplicate branches. The scores fall. Separate behavioral tests establish what stayed the same.'),
    'witness': ('Witness','Witness','Observe an execution','Witness instruments program code and records which tests reach individual statements, branches and functions. DeepTest and UntangleIt consume this evidence.','A recorded path shows what ran. It leaves the purpose of the activity open to investigation.'),
    'deeptest': ('DeepTest','DeepTest','Find gaps in a test suite','DeepTest runs tests and reports which lines they cover. A developer can find missed paths and add cases for them.','Reaching a line does not establish that the test checked its result. The inventory verifier uses independently specified expectations.'),
    'untangleit': ('UntangleIt','UntangleIt','Review a refactoring','UntangleIt identifies complex methods and guides a developer through a smaller implementation. It compares measurements and behavioral observations before and after an edit.','The developer reviews the evidence. Agreement on observed cases leaves untested behavior open.'),
    'keepsafe': ('KeepSafe','keepsafe','Review changes to code','KeepSafe helps developers monitor changes. Its own workflows also serve as subjects for studies of how several activities achieve a larger purpose.','The compositional study compared deterministic analysis and model contributions. Consult the recorded results before drawing conclusions about other programs.'),
    'madt': ('MADTPackage','MADTPackage','Install companion tools together','The extension pack groups KeepSafe, DeepTest and UntangleIt for developers who use VS Code.','The pack distributes the companion tools. The Intellectus research runtime has its own setup procedure.'),
}
for slug, (name,path,task,description,limit) in components.items():
    docs[slug]=(name, f"{description}\n\n## {task}\n{limit}\n\n[Explore {name} source]({repo}/tree/main/{path}) · [Review results](analytics.md) · [Developer guide](developer-guide.md)")
docs['projects']=(docs['projects'][0], 'Choose a component to explore its role, scope and source.\n\n'+'\n'.join(f'- [{v[0]}]({k}.md) — {v[2]}' for k,v in components.items())+'\n- [Colibri](colibri-setup.md) — Set up local inference\n\n## Integration status\n'+docs['projects'][1])

archive = site / "ArchitectureRepository"
shutil.copytree(root / "ArchitectureRepository", archive, dirs_exist_ok=True)
entries = []
for p in sorted(archive.rglob("*")):
    if p.is_file():
        rel = p.relative_to(archive).as_posix()
        entries.append('<li><a href="ArchitectureRepository/'+quote(rel)+'">'+html.escape(rel.removesuffix('.md'))+'</a></li>')
docs['archive']=('Research archive','Browse the original protocols, source files, data and assessments.')
groups={k:v.split() for k,v in groups.items()}
section={s:k for k,slugs in groups.items() for s in slugs}
assert set(section)==set(docs), set(section)^set(docs)
(site/'style.css').write_text('@import url("theme/theme.css");\n@import url("theme/layout.css");\n@import url("theme/components.css");\n@import url("theme/charts.css");\n')
# Pull both snippets from the original experiment so the example stays verifiable.
def source_example():
    trial = root / 'ArchitectureRepository/experiments/RT-1'
    excerpts = []
    for language, filename, start, stop, repeat in [
        ('Python', 'original.py', 3, 8, 5),
        ('TypeScript', 'run-01/generated.ts', 2, 8, 4),
    ]:
        lines = (trial / filename).read_text(encoding='utf-8').splitlines()
        excerpt = []
        for number in range(start, stop+1):
            line = html.escape(lines[number-1][4:])
            excerpt.append(f'<mark>{line}</mark>' if number==repeat else line)
        caption = f'{language} · {Path(filename).name} · lines {start}–{stop}'
        code = '\n'.join(excerpt)
        excerpts.append(f'<figure><figcaption>{caption}</figcaption><pre><code>{code}</code></pre></figure>')
    return ''.join(excerpts)

home=(src/'theme/home.html').read_text(encoding='utf-8').replace('{{RT1_EXCERPTS}}',source_example())
# Share the public project definition with the Markdown overview.
definition, capabilities, goal, _ = docs['index'][1].split('\n\n', 3)
home = home.replace('{{INTRODUCTION}}', (
    f'<p class="mission">{inline(definition)}</p>'
    f'<p>{inline(capabilities)}</p><p>{inline(goal)}</p>'
))
search=[]
def link(s,label,current):
    attr=' aria-current="page"' if current else ''
    return f'<a href="{s}.html"{attr}>{html.escape(label)}</a>'

def shell(slug,title,content,description):
    group=section[slug]
    nav=''.join(link(items[0],key,key==group) for key,items in groups.items())
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{'Intellectus | Semantic software engineering' if slug=='index' else html.escape(title)+' | Intellectus'}</title><meta name="description" content="{html.escape(description)}">
<link rel="stylesheet" href="style.css"><script defer src="search.js"></script><script defer src="theme/site.js"></script></head>
<body><header><a href="#content" class="skip">Skip to content</a>
<div class="wrap mast"><a href="index.html" class="brand"><img src="theme/intellectus.png" alt="">INTELLECTUS</a>
<div class="tools"><a href="{repo}">GitHub ↗</a><button id="open" aria-label="Search documentation">Search</button><button id="mode" aria-label="Switch color theme">◐</button></div></div>
<nav aria-label="Main"><div class="wrap">{nav}</div></nav>
<dialog aria-label="Site search"><form method="dialog"><label>Search Intellectus<input id="query" type="search" autofocus></label><button>Close</button></form><div id="results" aria-live="polite"></div></dialog></header>
<main id="content">{content}</main>
<footer><div class="wrap"><b>Intellectus</b><a href="vision.html">Project goals</a><a href="archive.html">Archive</a><a href="charter.html">Charter</a><a href="glossary.html">Glossary</a><a href="community.html">Contribute</a><a href="{repo}">Source</a></div></footer></body></html>'''

for slug,(title,body) in docs.items():
    content=render(body) if slug!='index' else home
    plain=html.unescape(re.sub(r'<[^>]+>', ' ',content))
    plain=' '.join(plain.split())
    if slug=='index':
        plain=plain.removeprefix('Intellectus ').strip()
    search.append([slug+'.html',title,plain])
    if slug!='index':
        group=section[slug]
        items=groups[group]
        siblings=''.join(link(s,docs[s][0],s==slug) for s in items)
        if slug=='archive':
            content+='<label>Filter by file or folder<input type="search" id="filter"></label><ul id="files">'+''.join(entries)+'</ul>'
        toc=[]
        def heading(m):
            anchor=m[1] or f'section-{len(toc)+1}'
            toc.append(f'<a href="#{anchor}">{m[2]}</a>')
            return f'<h2 id="{anchor}">{m[2]}</h2>'
        content=re.sub(r'<h2(?: id="([^"]+)")?>([^<]+)</h2>',heading,content)
        if len(toc)>2:
            siblings+='<strong>On this page</strong>'+''.join(toc)
        i=items.index(slug)
        paging=''.join(link(items[j],arrow+docs[items[j]][0],False) for j,arrow in [(i-1,'← '),(i+1,'Next → ')] if 0<=j<len(items))
        content=f'''<div class="wrap reader"><aside><details open><summary>{group}</summary>{siblings}</details></aside>
        <article><div class="label"><a href="index.html">Home</a> / <a href="{items[0]}.html">{group}</a></div>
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
