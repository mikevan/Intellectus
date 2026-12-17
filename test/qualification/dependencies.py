"""Fetch missing measurement/build inputs only, verifying pinned SHA-256."""
import hashlib
from pathlib import Path
from urllib.request import urlopen

root = Path(__file__).resolve().parents[2]
tools = root / ".intellectus-local/tools"
pins = {
    "com/google/code/gson/gson/2.11.0/gson-2.11.0.jar":"57928d6e5a6edeb2abd3770a8f95ba44dce45f3b23b7a9dc2b309c581552a78b",
    "org/jacoco/org.jacoco.agent/0.8.13/org.jacoco.agent-0.8.13-runtime.jar":"47e700ccb0fdb9e27c5241353f8161938f4e53c3561dd35e063c5fe88dc3349b",
    "org/jacoco/org.jacoco.cli/0.8.13/org.jacoco.cli-0.8.13-nodeps.jar":"8f748683833d4dc4d72cea5d6b43f49344687b831e0582c97bcb9b984e3de0a3"
}

def prepare():
    tools.mkdir(parents=True,exist_ok=True)
    for artifact, digest in pins.items():
        path = tools / Path(artifact).name
        data = path.read_bytes() if path.exists() else urlopen("https://repo.maven.apache.org/maven2/"+artifact,timeout=60).read()
        if hashlib.sha256(data).hexdigest()!=digest:
            raise ValueError("Checksum mismatch "+artifact)
        if not path.exists():
            path.write_bytes(data)
    return [tools / Path(key).name for key in pins]

if __name__ == "__main__":
    prepare()
