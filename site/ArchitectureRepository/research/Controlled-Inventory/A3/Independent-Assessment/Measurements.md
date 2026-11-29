# A3 deterministic measurements

| Stage | System B | User B | Prior array B | Visible output B | Parsed output B | Prompt tokens | Δ prompt tokens | Completion tokens | Seconds | Input duplicates | Output duplicates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01-Flow | 962 | 3672 | 2 | 9437 | 9650 | 1036 | — | 2665 | 903.3 | 0 | 0 |
| 02-Concept | 985 | 11930 | 8260 | 6330 | 6524 | 3237 | 2201 | 1801 | 865.3 | 0 | 0 |
| 03-Relation | 1002 | 16688 | 13018 | 9387 | 9613 | 4611 | 1374 | 3043 | 1313.5 | 0 | 0 |
| 04-Invariant | 1156 | 24630 | 20960 | 13423 | 13707 | 7179 | 2568 | 4122 | 1842.4 | 0 | 0 |
| 05-Verification | 1120 | 36199 | 32529 | 13746 | 14007 | 10685 | 3506 | 3884 | 2104.4 | 0 | 0 |
| 06-Consolidation | 1242 | 45538 | 41868 | 10226 | — | 13322 | 2637 | 3062 | 1583.4 | 0 | — |

Every request contains a system message and a user JSON document. See the
[machine-readable measurements](Measurements.json) for each component, prior artifact,
content comparison and hash check. Counts describe exact record equality under the
stated comparison rule. Semantic overlap requires independent assessment.
