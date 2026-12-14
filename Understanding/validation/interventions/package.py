"""Package the public replay with the public 1.3 commitments and 3.3 traces."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[2] / 'site/ArchitectureRepository/evidence'
DEST = BASE / 'wbs-3.4'


def save(path, value):
    path.write_bytes((json.dumps(value, indent=2) + '\n').encode())


def stage(path):
    for item, member, target, expected in [
        ('1.3-v2', 'public.json', 'public.json', '1cfa09ad4676955486121e804dd63e3ae2a196d8cbc7dea92e83510929f944cd'),
        ('3.3-v1', 'recorded/traces.json', 'routing-traces.json', '857fae150afec121de31db823c9d529225564819efcdbf41b11b0ce63cafefb0')]:
        source = BASE / ('wbs-' + item.split('-')[0]) / ('wbs-' + item + '.zip')
        if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
            raise ValueError('source checksum ' + item)
        with zipfile.ZipFile(source) as z:
            (path / target).write_bytes(z.read(member))
    for name in ('reference.py', 'intake.py', 'demo.py', 'sample.json', 'expected.json',
                 'test_reference.py', 'verify.py', 'README.txt'):
        (path / name).write_bytes((ROOT / name).read_text(encoding='utf8').encode())
    sys.path.insert(0, str(path))
    import verify
    actual, traces = verify.run()
    out = path / 'recorded'
    out.mkdir()
    save(out / 'actual.json', actual)
    save(out / 'traces.json', traces)
    result = subprocess.run([sys.executable, '-B', 'test_reference.py', '-v'], cwd=path,
                            check=True, capture_output=True, text=True)
    (out / 'controls.txt').write_bytes(result.stderr.split('------')[0].rstrip().encode() + b'\n')
    hashes = {f.relative_to(path).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
              for f in sorted(path.rglob('*')) if f.is_file() and f.suffix != '.pyc'}
    save(path / 'manifest.json', dict(id='3.4', version='v1', files=hashes))
    return [*hashes, 'manifest.json']


def package():
    DEST.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        names = stage(path)
        archive = DEST / 'wbs-3.4-v1.zip'
        with zipfile.ZipFile(archive, 'w') as z:
            for name in names:
                z.writestr(zipfile.ZipInfo(name), (path / name).read_bytes(), zipfile.ZIP_DEFLATED)
        clean = path / 'clean'
        with zipfile.ZipFile(archive) as z:
            z.extractall(clean)
        for args in [['verify.py'], ['test_reference.py', '-v']]:
            subprocess.run([sys.executable, '-B', *args], cwd=clean, check=True)
        for name in ['sample.json', 'expected.json', 'recorded/traces.json', 'recorded/controls.txt']:
            (DEST / Path(name).name).write_bytes((clean / name).read_bytes())
        print(hashlib.sha256(archive.read_bytes()).hexdigest())


if __name__ == '__main__':
    package()
