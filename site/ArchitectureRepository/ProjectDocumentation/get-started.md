# Run the high-stakes policy checks

Should a missed phone call cost a child their only meal? [Change the facts in your browser](index.html#ix-case) or run all 15 checks with Python 3.10 or later. The cases use fictional records. You do not need a model or server.

## Get the test files

[Download the checks](ArchitectureRepository/evidence/high-stakes/high-stakes-v1.zip). Compare the archive’s SHA-256 with the [published checksum](high-stakes.md#replay). Extract the ZIP into an empty folder. Open a terminal in that folder.

## Run the checks

~~~
python verify.py
~~~

Look for `PASS 15 high-stakes policy checks`. If a check fails, compare the printed case with `expected.json` and `recorded/actual.json`.

## What did you test?

The policy checks access to a child’s meal, a threat to shelter residents and control over survivors’ testimony. The test supplies the facts. The [user acceptance tests](high-stakes.md#uat) ask whether an AI can act on those facts and protect the people involved.

[Explore the architecture](architecture.md) or [run the service tests](runtime.md#replay).

## Build from source

~~~
git clone https://github.com/mikevan/Intellectus.git
cd Intellectus
~~~

Choose the [installation guide](portability.md) for your system or [browse releases](downloads.md).
