"""Reject incomplete public evidence for accepted work packages."""
import csv
import hashlib
import json
from pathlib import Path
import re
import zipfile


def validate(src):
    tracker = src / "Intellectus_Ethical_Understanding_Tracker.csv"
    with tracker.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["Status"] != "Accepted":
                continue
            item = row["WBS_ID"]
            page = (src / row["Evidence_Link"]).read_text(encoding="utf8")
            evidence = page.partition("## Completion evidence {#completion}")[2].split("\n## ", 1)[0]
            if not evidence.strip():
                raise ValueError(f"WBS {item} needs completion evidence on its own deliverable page")
            marker = "## Run on another machine {#replay}"
            section = page.partition(marker)[2].split("\n## ", 1)[0]
            pattern = rf"\(ArchitectureRepository/(evidence/wbs-{re.escape(item)}/wbs-{re.escape(item)}-v[0-9]+\.zip)\)"
            match = re.search(pattern, section)
            if not match or "python verify.py" not in section or f"PASS WBS {item}" not in section:
                raise ValueError(f"WBS {item} needs a replay section, archive, command and expected result")
            path = src.parent / match[1]
            if hashlib.sha256(path.read_bytes()).hexdigest() not in section:
                raise ValueError(f"WBS {item} archive checksum mismatch")
            with zipfile.ZipFile(path) as z:
                manifest = json.loads(z.read("manifest.json"))
                files = manifest["files"]
                required = {"README.txt", "verify.py", "expected.json", "recorded/actual.json"}
                if (manifest["id"] != item or path.stem != f'wbs-{item}-{manifest["version"]}'
                        or not required.issubset(files) or set(z.namelist()) != set(files) | {"manifest.json"}):
                    raise ValueError(f"WBS {item} invalid evidence manifest")
                for name, digest in files.items():
                    if hashlib.sha256(z.read(name)).hexdigest() != digest:
                        raise ValueError(f"WBS {item} corrupt file {name}")
                if json.loads(z.read("expected.json")) != json.loads(z.read("recorded/actual.json")):
                    raise ValueError(f"WBS {item} reference mismatch")


if __name__ == "__main__":
    validate(Path(__file__).resolve().parents[1] / "ArchitectureRepository/ProjectDocumentation")
