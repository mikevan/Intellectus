# Validation failure and corrective actions for WBS 2.3 through 3.4

## What failed

After WBS 2.2 we continued testing new experiments in Python without adding the applicable requests to the Java and Karaf suites. We reported public replay results while leaving the product integration question unanswered. This was a failure in how we selected the system under test. It did not establish a defect in a Java provider.

The gap matters because a contributor could reproduce the library experiments and still have no evidence that an installed Intellectus service handles the same cases. For example, the mobile parcel in F-renamed reached its destination after a failed attempt. A runtime that skipped the failed attempt could still report the correct final state. That error would hide a period when readers were waiting.

## How to verify the gap

At revision dce14e1 inspect the case loader in IntellectusRuntime/test/karaf.py and the direct inputs in IntellectusRuntime/test/Direct.java. Compare them with Understanding/validation/behavior, routing and interventions. The 75-request runtime baseline uses earlier cases. Its composition inputs stop at 2.2. The later experiments verify reference scripts, stored records and replay integrity. The original archive and its measurements remain valid for their recorded scope.

## Why the gap persisted

The replay requirement checked that another person could rerun each experiment. It did not require an explicit mapping between an experimental claim and the installed service that should exhibit the behavior. The service input list was maintained separately. A new experiment could pass without that list changing. Reviewing file integrity and line coverage could not detect a missing experiment.

## Corrections and evidence needed to close them

| Area | Corrective action | How to establish the result |
|---|---|---|
| 2.3 and 2.4 | Run the same 24 plans through Java composition and the installed OSGi service. | Check ordered events, exceptions, links, goals and hashes. Compare the common fields against the 2.4 predictions. Count each plan once. |
| 3.3 | Replay each recorded schedule through temporal validation. | Check all 24 histories, then change the timing, retry or outcome. Keep the rejection reasons. Route selection remains external. |
| 3.1 and 3.2 | Add a native causal provider and bounded evaluation of alternatives. | Compare each setting, active dependency, value and rejection. Stop and restart the provider and recheck unrelated services. |
| 3.4 | Keep independent references outside the runtime. | Verify prior commitments and reject altered references. Public controls cannot establish blind performance. |
| Future work | Require a case inventory and separate evidence for each execution path. | Reject missing cases and unexpected outputs. Publish the reference, direct Java and registered service results separately. |

## What changed

The unchanged providers passed the expanded baseline of 126 service requests. Build 0.3.1 added a native causal provider and passed 191 registered requests and 212 direct Java tests. The inventory ties each public request to its source. In the lifecycle check, composition continued working while causal was absent. Restarting causal restored the identical response. The two replay archives preserve the before and after evidence. The gap in service testing for these public examples is closed.

## Closure rule

Record the unchanged-core run first. Preserve any differences alongside their cause and the rerun after correction. If the reference is wrong, retain it and issue a versioned correction. A missing provider is an open capability. A successful replay through temporal validation establishes the validity of a supplied history only. It cannot establish that the runtime chose a route.

The original public studies remain available. Independent replication of 2.4 and independent withheld references for 3.4 remain separate scientific questions. See the runtime page for current integration results and ADR 002 for the accepted design.
