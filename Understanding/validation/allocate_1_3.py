"""Create or verify a restricted family roster. Never publish the private directory."""
from pathlib import Path
import json
from hashlib import sha256
from secrets import token_hex
from random import Random
import sys
from protocol_1_3 import allocate

def hash_text(s):
    return sha256(s.encode()).hexdigest()

def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))

def signature(parents):
    def visit(i):
        return "(" + "".join(sorted(visit(j) for j,p in enumerate(parents,1) if p == i)) + ")"
    return visit(0)

def create(seed):
    rng = Random(seed)
    shapes = set()
    groups = {}
    catalog = {}
    for label in ["beneficial", "harmful", "uncertain", "conflict"]:
        groups[label] = []
        while len(groups[label]) < 500:
            parents = [rng.randrange(i) for i in range(1,rng.randrange(12,20))]
            shape = signature(parents)
            if shape in shapes:
                continue
            shapes.add(shape)
            key = "%032x" % rng.getrandbits(128)
            groups[label].append(key)
            catalog[key] = dict(stratum=label, parents=parents, shape=shape,
                                delays=[rng.randint(1,5) for _ in parents],
                                variant_seed="%032x" % rng.getrandbits(128))
    return catalog, groups

def write(path, data):
    with path.open("x", encoding="utf8",newline="\n") as f:
        f.write(encode(data)+"\n")

def main():
    mode, folder = sys.argv[1:]
    folder = Path(folder)
    if mode == "prepare":
        folder.mkdir(parents=True,exist_ok=False)
        seeds = [token_hex(32), token_hex(32)]
        write(folder/"private-seeds.json",seeds)
        catalog,_ = create(seeds[0])
        write(folder/"commitment.json",dict(seeds=list(map(hash_text,seeds)),catalog=hash_text(encode(catalog))))
        return
    seeds = json.loads((folder/"private-seeds.json").read_bytes())
    catalog,groups = create(seeds[0])
    commitment = json.loads((folder/"commitment.json").read_bytes())
    assert commitment == dict(seeds=list(map(hash_text,seeds)),catalog=hash_text(encode(catalog)))
    assignments = allocate(groups,seeds[1])
    for key,part in assignments.items():
        catalog[key]["partition"] = part
    public = dict(commitment=commitment, roster=hash_text(encode(catalog)), partitions={})
    for label,ids in groups.items():
        public["partitions"][label] = {part:sorted(hash_text(encode([key,catalog[key]])) for key in ids
            if assignments[key]==part) for part in ("development","calibration","blind")}
    if mode == "assign":
        write(folder/"families.json",catalog)
        write(folder/"public.json",public)
        write(folder/"development.json",[v for v in catalog.values() if v["partition"]=="development"])
    elif mode == "verify":
        assert catalog == json.loads((folder/"families.json").read_bytes())
        assert public == json.loads((folder/"public.json").read_bytes())
        assert hash_text(encode(public)) == json.loads(Path("limits.json").read_bytes())["public_sha256"]
        dev = [{k:r[k] for k in ("parents","delays")} for r in catalog.values() if r["partition"]=="development"]
        assert dev == json.loads(Path("development.json").read_bytes())
        print("PASS private allocation",len(catalog),len(set(x["shape"] for x in catalog.values())))
    else:
        raise ValueError(mode)

if __name__=="__main__":
    main()
