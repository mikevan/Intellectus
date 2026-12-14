"""Build and replay the public WBS 2.4 evidence archive."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import verify

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[2] / 'site/ArchitectureRepository/evidence'
DEST = BASE / 'wbs-2.4'


def controls(path):
    result = subprocess.run([sys.executable, '-B', 'test_behavior.py', '-v'],
                            cwd=path, capture_output=True, check=True, text=True)
    return result.stderr.split('----------------------------------------------------------------------')[0]


def stage(path):
    for name in ['README.txt', 'predict.py', 'verify.py', 'test_behavior.py']:
        (path / name).write_bytes((ROOT / name).read_text(encoding='utf8').encode())
    fixture = BASE / 'wbs-2.3' / verify.FIXTURE
    with ZipFile(fixture) as z:
        (path / 'inputs.json').write_bytes(z.read('inputs.json'))
    out = path / 'recorded'
    out.mkdir()
    verify.freeze(path, out)
    (path / verify.FIXTURE).write_bytes(fixture.read_bytes())
    verify.assess(path, out)
    expected = {}
    for variant in ('original', 'renamed', 'rebuilt'):
        cases = {key + '-' + variant: dict(events=5 if key in 'FG' else 4, mismatches=[])
                 for key in 'ABCDEFGH'}
        expected[variant] = dict(exact=8, cases=cases)
    verify.save(path / 'expected.json', expected)
    (out / 'actual.json').write_bytes((out / 'scores.json').read_bytes())
    (out / 'controls.txt').write_bytes(controls(path).encode())
    files = {f.relative_to(path).as_posix(): verify.sha(f.read_bytes())
             for f in sorted(path.rglob('*')) if f.is_file()}
    verify.save(path / 'manifest.json', dict(id='2.4', version='v1', files=files))
    return [*files, 'manifest.json']


def package():
    DEST.mkdir(exist_ok=True)
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        names = stage(path)
        archive = DEST / 'wbs-2.4-v1.zip'
        with ZipFile(archive, 'w') as z:
            for name in names:
                z.writestr(ZipInfo(name), (path / name).read_bytes(), ZIP_DEFLATED)
        clean = path / 'clean'
        with ZipFile(archive) as z:
            z.extractall(clean)
        for args in [[], ['predict', 'fresh'], ['score', 'fresh']]:
            subprocess.run([sys.executable, '-B', 'verify.py', *args], cwd=clean, check=True)
        verify.require(controls(clean) == (clean / 'recorded/controls.txt').read_text(), 'controls')
        for name in ['commitment.json', 'scores.json', 'predictions.json', 'controls.txt']:
            (DEST / name).write_bytes((clean / 'recorded' / name).read_bytes())
        print(verify.sha(archive.read_bytes()))


if __name__ == '__main__':
    package()
