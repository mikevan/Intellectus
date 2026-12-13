"""Validate local references in the generated website."""
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links = []
        self.anchors = set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if value and name in ("href", "src", "poster"):
                self.links.append(value)
            if value and (name == "id" or tag == "a" and name == "name"):
                self.anchors.add(value)


root = Path(sys.argv[1]).resolve(strict=True)
pages = {path.resolve(): Page(path.read_text(encoding="utf-8-sig"))
         for path in root.rglob("*.html") if "ArchitectureRepository" not in path.relative_to(root).parts or path.with_suffix(".md").is_file()}
# Check generated record views and leave frozen standalone HTML untouched.
references = {path: page.links for path, page in pages.items()}
for path in root.rglob("*.css"):
    if "ArchitectureRepository" not in path.relative_to(root).parts:
        references[path] = re.findall(r"""url\(\s*['"]?([^'")]+)""", path.read_text(encoding="utf-8-sig"))

failures = set()
checked = 0
for origin, links in references.items():
    for link in links:
        parts = urlsplit(link)
        if parts.scheme not in ("", "file") or parts.netloc:
            if parts.scheme != "file":
                continue
        checked += 1
        relative = unquote(parts.path)
        if relative.endswith(".md"):
            failures.add((origin.relative_to(root).as_posix(),link))
        target = ((root / relative.lstrip("/")) if relative.startswith("/") else origin.parent / relative
                  if relative else origin).resolve()
        if parts.scheme == "file" or not target.is_relative_to(root) or not target.exists():
            failures.add((origin.relative_to(root).as_posix(), link))
            continue
        if parts.fragment and target in pages and unquote(parts.fragment) not in pages[target].anchors:
            failures.add((origin.relative_to(root).as_posix(), link))
for path, link in sorted(failures):
    print(f"{path}: {link}")
print(f"Checked {checked} local references in {len(pages)} HTML pages. {len(failures)} broken.")
sys.exit(bool(failures))

