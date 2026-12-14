"""Package the public replay with the archived 2.1 and 3.1 rules."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[2] / 'site/ArchitectureRepository/evidence'
DEST = BASE / 'wbs-3.3'


def save(path, value):
    path.write_bytes((json.dumps(value, indent=2) + '\n').encode())


def stage(path):
    source = BASE / 'wbs-3.1/wbs-3.1-v1.zip'
    if hashlib.sha256(source.read_bytes()).hexdigest() != '87974e3840a6ca283b43318c5d4b962aabc04945df289e07c28a260a1c08f8f3':
        raise ValueError('WBS 3.1 checksum')
    with zipfile.ZipFile(source) as z:
        for name in ('architecture.py', 'packet.json', 'model.json', 'causal.py'):
            (path / name).write_bytes(z.read(name))
    temporal = BASE / 'wbs-2.1/wbs-2.1-v1.zip'
    if hashlib.sha256(temporal.read_bytes()).hexdigest() != '85595cad3e3c1750564a66b2cd976e7eac2e05b2160c51512779c961a716c7ed':
        raise ValueError('WBS 2.1 checksum')
    with zipfile.ZipFile(temporal) as z:
        if json.loads(z.read('packet.json')) != json.loads((path / 'packet.json').read_bytes()):
            raise ValueError('inconsistent packet')
        for name in ('temporal_schema.py', 'temporal-library.json', 'temporal-trace.json'):
            (path / name).write_bytes(z.read(name))
    for name in ('routing.py', 'cases.json', 'expected.json',
                 'test_routing.py', 'verify.py', 'README.txt'):
        (path / name).write_bytes((ROOT / name).read_text(encoding='utf8').encode())
    sys.path.insert(0, str(path))
    import verify
    actual, traces = verify.run()
    out = path / 'recorded'
    out.mkdir()
    save(out / 'actual.json', actual)
    save(out / 'traces.json', traces)
    result = subprocess.run([sys.executable, '-B', 'test_routing.py', '-v'], cwd=path,
                            check=True, capture_output=True, text=True)
    (out / 'controls.txt').write_bytes(result.stderr.split('------')[0].rstrip().encode() + b'\n')
    hashes = {f.relative_to(path).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
              for f in sorted(path.rglob('*')) if f.is_file() and f.suffix != '.pyc'}
    save(path / 'manifest.json', dict(id='3.3', version='v1', files=hashes))
    return [*hashes, 'manifest.json']


def package():
    DEST.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        names = stage(path)
        archive = DEST / 'wbs-3.3-v1.zip'
        with zipfile.ZipFile(archive, 'w') as z:
            for name in names:
                z.writestr(zipfile.ZipInfo(name), (path / name).read_bytes(), zipfile.ZIP_DEFLATED)
        clean = path / 'clean'
        with zipfile.ZipFile(archive) as z:
            z.extractall(clean)
        for args in [['verify.py'], ['test_routing.py', '-v']]:
            subprocess.run([sys.executable, '-B', *args], cwd=clean, check=True)
        for name in ['cases.json', 'expected.json', 'recorded/traces.json', 'recorded/controls.txt']:
            (DEST / Path(name).name).write_bytes((clean / name).read_bytes())
        print(hashlib.sha256(archive.read_bytes()).hexdigest())


if __name__ == '__main__':
    package()
