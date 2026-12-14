"""Freeze predictions before opening the 2.3 scoring references."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
FIXTURE = 'wbs-2.3-v1.zip'
DIGEST = '6f1f2510353dd9df46f3dc6f3d89382a2fb5a256c50f5659fdf22cca46d5a6d9'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def save(path, data):
    path.write_bytes((json.dumps(data, sort_keys=True, indent=2) + '\n').encode())


def freeze(root, out):
    source = (root / 'predict.py').read_bytes()
    inputs = (root / 'inputs.json').read_bytes()
    with TemporaryDirectory() as tmp:
        (Path(tmp) / 'predict.py').write_bytes(source)
        result = subprocess.run([sys.executable, '-I', '-S', '-B', 'predict.py'],
                                input=inputs, cwd=tmp, capture_output=True, check=True)
    save(out / 'predictions.json', json.loads(result.stdout))
    save(out / 'commitment.json', {'predict.py': sha(source), 'inputs.json': sha(inputs),
                                    'predictions.json': sha((out / 'predictions.json').read_bytes())})


def references(root):
    archive = root / FIXTURE
    require(sha(archive.read_bytes()) == DIGEST, 'fixture checksum')
    with ZipFile(archive) as z:
        require(z.read('inputs.json') == (root / 'inputs.json').read_bytes(), 'fixture inputs')
        return json.loads(z.read('expected.json')), json.loads(z.read('recorded/flows.json'))


def compare(prediction, expected, reference):
    history = {party: [] for party in prediction['final']}
    for event in prediction['events']:
        history[event['party']].append(event['outcome'] + ':' + event['after'])
    history['unmet'] = sorted(prediction['unmet'])
    composition = reference['composition']
    checks = {'answer key': history == expected,
              'execution': history == reference['execution'],
              'events': prediction['events'] == composition['trace']['events'],
              'final': prediction['final'] == composition['trace']['final'],
              'unmet': prediction['unmet'] == composition['unmet']}
    return [field for field, matched in checks.items() if not matched]


def score(predictions, expected, flows):
    variants = ['original', 'renamed', 'rebuilt']
    keys = {case + '-' + v for case in expected for v in variants}
    require(len(expected) == 8 and predictions.keys() == flows.keys() == keys, 'case set')
    report = {}
    for variant in variants:
        cases = {}
        for case, answer in expected.items():
            key = case + '-' + variant
            failures = compare(predictions[key], answer, flows[key])
            cases[key] = dict(events=len(predictions[key]['events']), mismatches=failures)
        report[variant] = dict(exact=sum(not c['mismatches'] for c in cases.values()), cases=cases)
    return report


def assess(root, out):
    frozen = json.loads((out / 'commitment.json').read_bytes())
    for name, digest in frozen.items():
        directory = out if name == 'predictions.json' else root
        require(sha((directory / name).read_bytes()) == digest, name + ' changed')
    predictions = json.loads((out / 'predictions.json').read_bytes())
    report = score(predictions, *references(root))
    save(out / 'scores.json', report)
    for name, group in report.items():
        print(name, group['exact'], '/', len(group['cases']))
    require(all(group['exact'] == 8 for group in report.values()), 'see scores.json')


def verify():
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        freeze(ROOT, out)
        assess(ROOT, out)
        manifest = json.loads((ROOT / 'manifest.json').read_bytes())
        for name, digest in manifest['files'].items():
            require(sha((ROOT / name).read_bytes()) == digest, name)
        for file in out.iterdir():
            require(file.read_bytes() == (ROOT / 'recorded' / file.name).read_bytes(), file.name)
        require(json.loads((out / 'scores.json').read_bytes()) ==
                json.loads((ROOT / 'expected.json').read_bytes()), 'expected scores')
    print('PASS WBS 2.4 | 24 public plans')


if __name__ == '__main__':
    if len(sys.argv) == 1:
        verify()
    else:
        mode, folder = sys.argv[1:]
        out = Path(folder)
        if mode == 'predict':
            out.mkdir()
            freeze(ROOT, out)
            print('Saved predictions and SHA-256 hashes in', out)
        elif mode == 'score':
            assess(ROOT, out)
        else:
            raise SystemExit('Use predict or score followed by a run folder')
