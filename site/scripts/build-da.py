"""Render the Devil's Advocate report and diagrams using the site's existing theme."""
from pathlib import Path
import html
import re
import shutil

root = Path(__file__).resolve().parent.parent


def inline(text):
    text = html.escape(text)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    return text


def render(text):
    result = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if not line.strip():
            continue
        image = re.fullmatch(r'!\[([^\]]+)\]\(([^)]+)\)', line)
        if image:
            alt, path = image.groups()
            result.append(f'<figure><img src="{html.escape(path)}" alt="{html.escape(alt)}"><figcaption>{html.escape(alt)}</figcaption></figure>')
        elif line.startswith('#'):
            level = min(len(line)-len(line.lstrip('#')), 6)
            result.append(f'<h{level}>{inline(line.lstrip("# "))}</h{level}>')
        elif line.startswith('|'):
            rows = [line]
            while i < len(lines) and lines[i].startswith('|'):
                rows.append(lines[i]); i += 1
            result.append('<div class="table-wrap"><table>')
            for index, row in enumerate(rows):
                cells = [c.strip() for c in row.strip('|').split('|')]
                if all(re.fullmatch(r'[:\- ]+', c) for c in cells):
                    continue
                tag = 'th' if index == 0 else 'td'
                result.append('<tr>'+''.join(f'<{tag}>{inline(c)}</{tag}>' for c in cells)+'</tr>')
            result.append('</table></div>')
        elif re.match(r'^\d+\. ', line):
            result.append('<ol>')
            while True:
                result.append('<li>'+inline(re.sub(r'^\d+\. ', '', line))+'</li>')
                if i >= len(lines) or not re.match(r'^\d+\. ', lines[i]): break
                line = lines[i]; i += 1
            result.append('</ol>')
        else:
            result.append('<p>'+inline(line)+'</p>')
    return '\n'.join(result)


def build(section='DA'):
    source = root / 'research' / section
    destination = root / 'public' / 'research' / section
    content = render((source / 'README.md').read_text(encoding='utf-8-sig'))
    # Reuse the standard Research page chrome, without changing its wording,
    # brand, nav entries, review banner or footer. Only relative URLs differ.
    research = (root / 'public' / 'research.html').read_text(encoding='utf-8-sig')
    title = 'Devil’s Advocate' if section == 'DA' else 'Research Advocate'
    header = re.search(r'<header>.*?</header>', research, re.S).group(0)
    banner = re.search(r'<main>\s*(<div class="review">.*?</div>)', research, re.S)
    footer = re.search(r'<footer>.*?</footer>', research, re.S).group(0)
    def relative_urls(fragment):
        return re.sub(r'(href|src)="(?![a-zA-Z]+:|/|#)([^" ]+)"', r'\1="../../\2"', fragment)
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)} | Intellectus</title>'
            '<link rel="stylesheet" href="../../style.css">'
            '<style>main li{margin:.8rem 0;line-height:1.65}figure{max-width:960px}'
            'figure img{display:block;width:100%;height:auto}h2{margin-top:2.5rem}</style>'
            '</head><body>' + relative_urls(header) + '<main>' +
            (banner.group(1) if banner else '') + content + '</main>' +
            relative_urls(footer) + '</body></html>')
    (source / 'index.html').write_text(page, encoding='utf-8')
    destination.mkdir(parents=True, exist_ok=True)
    for item in source.iterdir():
        if item.is_file():
            shutil.copy2(item, destination / item.name)


if __name__ == '__main__':
    build()
