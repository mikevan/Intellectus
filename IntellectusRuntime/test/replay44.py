"""Recreate public tests or verify an authorized, already-scored run in a fresh directory."""
from pathlib import Path
import json, shutil, sys, tempfile, subprocess, os
from hashlib import sha256

test=Path('IntellectusRuntime/test')
python=[sys.executable,'-B']
dest=Path(tempfile.mkdtemp(prefix='w44-'))
print('Replay directory',dest,flush=True)
source=Path(sys.argv[2]) if len(sys.argv)>2 else Path('recorded/public')
run=dest/'evaluation'
private=len(sys.argv)>2
if private:
    expected=json.loads(Path('recorded/commitment.json').read_bytes())['receipt_sha256']
    if sha256((source/'receipt.json').read_bytes()).hexdigest()!=expected:
        raise SystemExit('Private receipt differs')
    os.environ['INTELLECTUS_RECEIPT']=expected
    run.mkdir()
    for name in ['queries.json','references.json','receipt.json']:
        shutil.copyfile(source/name,run/name)
else:
    subprocess.run(python+[test/'validation44.py',run],check=True)
subprocess.run(python+[test/'test_score44.py'],check=True)
subprocess.run(python+[test/'karaf.py',sys.argv[1],'--measure','--trees',run],check=True)
subprocess.run(python+[test/'score44.py',run],check=True)
for name in ['queries.json','references.json','receipt.json','trees.in','trees.out','trees.direct',
             'predictions.json','parties.csv','summary.json']:
    left,right=(source/name).read_bytes(),(run/name).read_bytes()
    if private and name=='summary.json':
        left,right=json.loads(left),json.loads(right)
        del left['batch_seconds'],right['batch_seconds']
        published=json.loads(Path('recorded/held-out.json').read_bytes())
        del published['batch_seconds']
        if right!=published:
            raise SystemExit('Published summary differs')
    if left!=right:
        raise SystemExit('Replay differs: '+name)
print('Matched full restricted run' if private else 'Matched public development run')
