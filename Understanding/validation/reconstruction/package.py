"""Build the replay from the published 2.2 reference and the new fixtures."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT.parents[2] / 'site/ArchitectureRepository/evidence'
DEST = EVIDENCE / 'wbs-2.3'


def save(path, data):
    path.write_bytes((json.dumps(data, indent=2) + '\n').encode())


def stage(path):
    with zipfile.ZipFile(EVIDENCE / 'wbs-2.2/wbs-2.2-v1.zip') as archive:
        for name in ('composition-plan.json', 'composition.py', 'temporal_schema.py',
                     'temporal-library.json', 'packet.json'):
            (path / name).write_bytes(archive.read(name))
    for name in ('cases.json', 'expected.json', 'README.txt', 'verify.py', 'variants.py', 'test_controls.py'):
        (path / name).write_bytes((ROOT / name).read_text(encoding='utf8').encode())
    sys.path.insert(0, str(path))
    import verify
    (path / 'recorded').mkdir()
    for name, data in verify.run().items():
        save(path / name, data)
    hashes = {f.relative_to(path).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
              for f in sorted(path.rglob('*')) if f.is_file() and f.suffix != '.pyc'}
    save(path / 'manifest.json', dict(id='2.3', version='v1', files=hashes))
    return [*hashes, 'manifest.json']


def package():
    DEST.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        names = stage(path)
        replay = DEST / 'wbs-2.3-v1.zip'
        with zipfile.ZipFile(replay, 'w') as archive:
            for name in names:
                archive.writestr(zipfile.ZipInfo(name), (path / name).read_bytes(), zipfile.ZIP_DEFLATED)
        for name in ('inputs.json', 'expected.json', 'recorded/flows.json'):
            shutil.copyfile(path / name, DEST / Path(name).name)
        with zipfile.ZipFile(replay) as archive:
            archive.extractall(path / 'clean')
        subprocess.run([sys.executable, '-B', 'verify.py'], cwd=path / 'clean', check=True)
        subprocess.run([sys.executable, '-B', 'test_controls.py', '-v'], cwd=path / 'clean', check=True)
        print(hashlib.sha256(replay.read_bytes()).hexdigest())


if __name__ == '__main__':
    package()

