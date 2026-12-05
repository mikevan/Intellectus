"""Replay only the frozen S1-MVS B request; never score or repair outputs."""
import argparse
import hashlib
import json
from pathlib import Path
import time
import urllib.request

from run_s1_comparison import BASE, save


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("recovery", type=Path)
    args = parser.parse_args()
    original = args.original.resolve()
    stage = "03-B-Ontology-And-Dynamics"
    for name in ("01-Dynamical-Extension", "02-A-Ontology-Only", stage):
        path = original / name
        result = json.loads((path / "Operational-Results.json").read_text())
        complete = (result["stream_completed"] and result["finish_reason"] == "stop"
                    and not result["error"] and bool((path / "Response.txt").read_text()))
        if complete != (name != stage):
            raise RuntimeError(f"Unexpected completion status: {name}")
    source = original / stage / "Request.json"
    payload = source.read_bytes()
    request = json.loads(payload)
    freeze = json.loads((original / "Freeze.json").read_text())
    if any(request.get(k) != v for k, v in freeze["settings"].items()):
        raise RuntimeError("Request differs from frozen settings")
    health = json.load(urllib.request.urlopen(BASE + "/health", timeout=10))
    if health.get("context_tokens") != freeze["health"]["context_tokens"]:
        raise RuntimeError("Context differs from original run")
    scheduler = health.get("scheduler", {})
    if scheduler.get("active") or scheduler.get("queued"):
        raise RuntimeError("Colibri busy")
    models = json.load(urllib.request.urlopen(BASE + "/v1/models", timeout=10))
    if request["model"] not in [m["id"] for m in models["data"]]:
        raise RuntimeError("Original model ID unavailable")
    recovery = args.recovery.resolve()
    recovery.mkdir(parents=True, exist_ok=False)
    target = recovery / stage
    target.mkdir()
    (target / "Request.json").write_bytes(payload)
    save(recovery / "Provenance.json", {
        "original": str(original),
        "mode": "B-only exact request replay; not KV-cache continuation",
        "request_sha256": hashlib.sha256(payload).hexdigest(),
        "original_artifacts_sha256": {
            str(p.relative_to(original)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in original.rglob("*") if p.is_file()
        },
        "health": health, "models": models,
    })
    req = urllib.request.Request(BASE + "/v1/chat/completions", data=payload,
                                 headers={"Content-Type": "application/json"})
    start = time.monotonic()
    usage = finish = error = None
    done = False
    print("B-only replay started; raw stream and response retained incrementally.", flush=True)
    try:
        with (target / "Raw.sse").open("xb") as raw, (target / "Response.txt").open("x") as out:
            with urllib.request.urlopen(req, timeout=3600) as response:
                for line in response:
                    raw.write(line)
                    raw.flush()
                    if not line.startswith(b"data:"):
                        continue
                    message = line[5:].strip()
                    if message == b"[DONE]":
                        done = True
                        break
                    if not message:
                        continue
                    event = json.loads(message)
                    usage = event.get("usage") or usage
                    for choice in event.get("choices", []):
                        out.write(choice.get("delta", {}).get("content") or "")
                        out.flush()
                        finish = choice.get("finish_reason") or finish
    except (Exception, KeyboardInterrupt) as exc:
        error = repr(exc)
    save(target / "Operational-Results.json", {
        "seconds": time.monotonic() - start, "usage": usage,
        "finish_reason": finish, "stream_completed": done, "error": error,
    })
    if error or not done or finish != "stop" or not (target / "Response.txt").stat().st_size:
        raise SystemExit("B incomplete; evidence preserved without repair.")
    print("B operationally complete; independent assessment pending.", flush=True)


if __name__ == "__main__":
    main()
