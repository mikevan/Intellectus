# Storage restart test

Run the [runtime replay](../README.md) with a fresh store. The probe calls the Python linguistic adapter for eligible(total). It writes four records through the Java KnowledgeStore service, covering the name, fingerprint, greater-than predicate and its complement. The test stops the adapter and restarts the store bundle before recall. After the adapter returns, comparison requires the same bytes.

Inspect trial.ndjson and the three INTELLECTUS_PERSIST_PASS lines in console.log. The fingerprint must be e65298394ded8fe272f143ba and the threshold must distinguish 100 from 101. Learn, recall and compare must report the same SHA-256. Direct controls test reopening, duplicate writes, invalid paths and absent records. These checks cover a single synthetic rule and bundle restart. They establish no guarantee about crash recovery or general reasoning.
