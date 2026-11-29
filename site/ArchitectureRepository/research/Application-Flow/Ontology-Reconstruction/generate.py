"""Ask Colibri to generate TypeScript using only the behavioral ontology."""
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).parent
MODEL = "intellectus-qwen36"
ONTOLOGY = ROOT / "greeting-ontology.jsonld"
REFINED = "--refined" in sys.argv
EVIDENCE = ROOT / ("generation-02.json" if REFINED else "generation-01.json")
SYSTEM = (
    "Implement a language-independent behavioral contract in TypeScript. "
    "Use only the supplied ontology as the behavioral specification. "
    "Return only TypeScript source, with no Markdown fences, imports, console output, "
    "filesystem access, network access, or explanations. "
    "Export exactly one function named greetGroup with signature "
    "(primary: string, secondary: string, loud?: boolean): string. "
    "The optional boolean maps false/omitted to normal and true to loud. "
    "Inputs are guaranteed to be within the declared scope. Keep the implementation concise."
)


def main():
    ontology = ONTOLOGY.read_bytes()
    instruction = SYSTEM
    if REFINED:
        instruction += (
            " Pay special attention to NormalizeCandidate. Determine whether uppercase and "
            "lowercase ASCII letters occur anywhere in the entire trimmed input, across "
            "all separated letter runs. Nonletters do not affect that classification. "
            "For uniform casing, then capitalize each letter run separately."
        )
    messages = [{"role": "system", "content": instruction},
                {"role": "user", "content": ontology.decode("utf-8")}]
    collect(messages, EVIDENCE, "ontology_sha256", ontology, 1536)


def collect(messages, output, digest_key, source, token_budget):
    payload = {"model": MODEL, "messages": messages, "stream": True,
               "temperature": 0, "max_tokens": token_budget}
    headers = {"Content-Type": "application/json"}
    if key := os.environ.get("COLI_API_KEY"):
        headers["Authorization"] = "Bearer " + key
    request = Request("http://127.0.0.1:8000/v1/chat/completions",
                      data=json.dumps(payload).encode(), headers=headers)
    started = time.monotonic()
    chunks = []
    finish = None
    model = None
    done = False
    with output.open("x", encoding="utf-8") as evidence:
        try:
            with urlopen(request, timeout=600) as response:
                for line in response:
                    if not line.startswith(b"data:"):
                        continue
                    data = line[5:].strip()
                    if data == b"[DONE]":
                        done = True
                        break
                    event = json.loads(data)
                    if "error" in event:
                        raise ValueError(event["error"])
                    model = event.get("model", model)
                    for choice in event.get("choices", []):
                        finish = choice.get("finish_reason") or finish
                        content = choice.get("delta", {}).get("content")
                        if isinstance(content, str):
                            chunks.append(content)
        finally:
            json.dump({"request": payload, digest_key: hashlib.sha256(source).hexdigest(),
                       "response_model": model, "finish_reason": finish, "done": done,
                       "elapsed_seconds": time.monotonic() - started, "content": "".join(chunks)},
                      evidence, indent=2)
            evidence.write("\n")
    if not done or finish != "stop" or not chunks:
        raise ValueError(f"Incomplete generation: {finish}")
    print(f"Saved {len(chunks)} response content chunks.")


if __name__ == "__main__":
    main()
