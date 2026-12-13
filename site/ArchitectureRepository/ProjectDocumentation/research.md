# Learning from consequences

Our goal is to give AI the capacity to develop and apply its own ethical principles. To decide whether to act, a system first needs to anticipate how its actions affect others. Intellectus uses software to test how much a system can learn from observing actions, interactions and their consequences.

## What have we demonstrated?

| Question | Finding | Inspect the evidence |
|---|---|---|
| Can a model recover the operations of a service? | It identified six inventory operations. A later investigation recovered how outstanding orders account for reserved stock. | [Initial assessment](ArchitectureRepository/research/Controlled-Inventory/Control/A1-Assessment.md) and [follow-up](ArchitectureRepository/research/Controlled-Inventory/A3/Independent-Assessment/Scientific-Assessment.md) |
| Can independent implementations share a rule? | Four implementations agreed. A withheld case exposed a fifth that appeared to agree. | [Compare six programs](equivalence.md) |
| Can behavior survive translation? | Python, TypeScript and reconstructed Python each passed 40,004 discount checks. The redundant branch survived too. | [Inspect RT-1](rt-1.md) |
| Can an observation mislead us? | A restore request could succeed at one stage and fail before completing the write. | [Trace the restore](workflows.md) |
| Does tracking quantities help? | Exact predictions rose from 26 to 32 of 46 manufacturing transitions. Both models missed blocked operations. | [Study interacting flows](investigations.md) |

## How we test understanding

We ask a second system to rebuild a program using only the knowledge the first system recovered. Then we repeat the acquisition in the other language. A missing condition becomes visible when a new sequence produces a different result. The [reconstruction protocol](round-trip.md) describes what each system can see and how we check its work.

We keep the program and tests fixed while revising the semantic model. We then test it on unfamiliar cases. A useful revision should explain earlier failures and improve predictions beyond the examples that prompted it.

## Evaluate the work

[Run a comparison](get-started.md) · [Inspect the measurements](analytics.md) · [Review the research plan](research-plan.md) · [Browse the archive](archive.md)

Read the [case for computational understanding](research/Advocate/index.html) alongside the [independent critique](research/DA/index.html). If you can construct a sequence that breaks a published rule, [bring it to the discussion](https://github.com/mikevan/Intellectus/discussions).
