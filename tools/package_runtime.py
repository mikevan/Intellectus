"""Assemble the offline Intellectus application without test or build directories."""
from hashlib import sha256
from pathlib import Path
import argparse
import re
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / 'src/IntellectusRuntime'
GSON = ROOT / '.intellectus-local/tools/gson-2.11.0.jar'
SUFFIXES = {'.py', '.js', '.mjs', '.html', '.css', '.inc', '.java', '.json'}
COMPONENTS = ('host', 'review', 'council', 'mcp', 'observation', 'java')
FORBIDDEN = re.compile(r'(^|[./_-])(tests?|spec|fixtures?|__tests__|probe|node_modules|__pycache__)([./_-]|$)', re.I)


def inputs():
    for name in ('__init__.py', 'settings.py'):
        yield RUNTIME / name
    for component in COMPONENTS:
        folder = RUNTIME / component
        if not folder.is_dir():
            raise FileNotFoundError(folder)
        for path in sorted(folder.rglob('*')):
            relative = path.relative_to(RUNTIME)
            if '__pycache__' in relative.parts:
                continue
            if path.is_symlink() or not path.resolve().is_relative_to(RUNTIME):
                raise ValueError(f'Unexpected link {path}')
            if FORBIDDEN.search(relative.as_posix()):
                raise ValueError(f'Test material in runtime source {path}')
            if path.is_file() and path.suffix in SUFFIXES:
                yield path
    yield ROOT / 'IntellectusRuntime/Start-Colibri.ps1'
    if sha256(GSON.read_bytes()).hexdigest() != '57928d6e5a6edeb2abd3770a8f95ba44dce45f3b23b7a9dc2b309c581552a78b':
        raise ValueError('Gson checksum mismatch')
    yield GSON


def build(destination):
    paths = list(inputs())
    with ZipFile(destination, 'x', compression=ZIP_DEFLATED) as archive:
        for file in paths:
            archive.write(file, file.relative_to(ROOT))
    print(f'Packaged {len(paths)} runtime files in {destination}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='New .zip file')
    build(parser.parse_args().destination)
