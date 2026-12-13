# Predicting interactions between flows

A factory can have enough raw material to start a job and nowhere to put the finished product. Tracking the amount of material explains part of the outcome. Predicting whether work stops also requires knowing when a capacity limit blocks the next action.

## Fluid dynamics and accumulation

We borrow ideas from fluid dynamics to describe what enters a process, what accumulates and what leaves. In the S1 manufacturing study, both models started from the same temporal ontology. One also tracked changes in quantities through discrete equations. We tested them on 12 withheld sequences.

| Measure | Ontology alone | With dynamics |
|---|---|---|
| Exact transitions | 26 of 46 | 32 of 46 |
| Conservation violations | 16 | 4 |
| Blocked outcomes identified | 0 of 5 | 0 of 5 |

Adding dynamics improved six more predictions and introduced two violations of finished stock capacity. Both models missed every blocked operation. A better model has to account for the decision to stop as well as the movement of material.

[Read the S1 assessment](ArchitectureRepository/research/Weekend-Spikes/S1-Assessment.md) · [Review the experiment register](ArchitectureRepository/research/Weekend-Spikes/Experiment-Register.md)

## Game theory and cooperation

When several specialists reach a conclusion together, which combinations contributed useful information? The cooperative game theory study proposes comparing groups of specialists on the same tasks. A useful contribution improves an independently measured outcome, such as identifying a dependency that another specialist missed.

## Game theory and competing objectives

An observed choice can be consistent with several objectives. A driver might slow down for a crossing or because traffic ahead has stopped. The strategic study asks what additional observations would distinguish competing explanations and how one participant's choices change another's response.

[Study protocols](ArchitectureRepository/research/Weekend-Spikes/README.md) · [Proposed ontology extensions](ArchitectureRepository/research/Weekend-Spikes/Logical-Flow-Ontology-Review.md) · [Mathematical reasoning proposal](ArchitectureRepository/research/Mathematical-Reasoning-Extensions.md)
