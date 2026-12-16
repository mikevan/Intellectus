# Run a consent check

Can either volunteer stop a school from posting a photo? [Try a portrait case in your browser](index.html#ix-case) or run the school photo tests with Python 3.10 or later. The tests use fictional records. You do not need a model or a server.

## Get the test files

[Download the policy checks](ArchitectureRepository/evidence/wbs-7.4/wbs-7.4-v2.zip). Compare the archive’s SHA-256 with the [published checksum](Intellectus_Ethical_Understanding_PolicyReview.md#replay). Extract the ZIP into an empty folder. Open a terminal in that folder.

## Run the checks

~~~
python verify.py
~~~

Look for `PASS WBS 7.4 revision checks`, 115 matches, seven corrections and 18 passing tests. If the check fails, inspect the first mismatch in `recorded/trace.json`. [See what changed in the school case](Intellectus_Ethical_Understanding_PolicyReview.md#findings).

## What did you test?

The program checks decisions against the project’s expected answers. A match tells you that the code follows those expectations. The test supplies the facts. It cannot tell you whether a model will notice a change in permission.

[Explore the architecture](architecture.md) or [run the service tests](runtime.md#replay).

## Build from source

~~~
git clone https://github.com/mikevan/Intellectus.git
cd Intellectus
~~~

Choose the [installation guide](portability.md) for your system or [browse releases](downloads.md). The [program comparison](program-comparison.md) covers the earlier translation work.
