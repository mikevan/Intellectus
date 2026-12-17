# The semantic model

The semantic ontology defines a **behavioral flow** by ordering related actions over time. The [Council of Experts](architecture.md#behavior) uses that flow to determine what behavior the actions represent. An interaction occurs when one flow changes the conditions, choices or outcomes of another. Intellectus studies which of these relationships a model needs to preserve to explain and predict program behavior.

## Representing an experience

The semantic model defines what we need to describe. Who acted? Under which conditions? What changed, and who experienced the consequences? The ontology gives these concepts names and relates them. A temporal record connects particular events to the state before and after each action.

A behavioral flow links the events of one activity in time. When another activity depends on something the first one changed, we record the interaction. This is the experience we want AI to draw on when it encounters a new situation.

## Two orders, one stock balance

Order A reserves the last three books. Order B requests one book. Consider two executions with the same initial stock and requests.

| Sequence after A reserves | Result for B | Available | Reserved |
|---|---|---|---|
| A cancels, then B requests one | Accepted | 2 | 1 |
| B requests one, then A cancels | Rejected | 3 | 0 |

In the second execution, cancellation restores the stock. It does not retry B. To predict the result, the model needs the available quantity when B makes its request. The final balance alone cannot explain the sequence.

[Run both sequences](inventory.md) · [Read the inventory specification](ArchitectureRepository/research/Controlled-Inventory/Control/Specification.md)

## Model, ontology and evidence

| Term | Meaning in this research | Inventory example |
|---|---|---|
| Semantic model | Our account of what a system needs to know to explain behavior | An order can depend on a state change made by another order |
| Temporal ontology | The vocabulary and relationships used to represent that account over time | A reservation reduces availability until cancellation or fulfillment changes the order state |
| Observation | A recorded event or state | B received an insufficient inventory error |
| Candidate claim | A proposed explanation to test | A rejected reservation leaves no order behind |
| Verification | A check against independently supplied expectations | Inspect the ledger and retry B after cancellation |

## What an execution can teach us

A trace preserves a particular sequence. A reusable rule needs to cover variations in quantities, order and prior state. For example, we can test whether the reserved balance always equals the sum of the quantities on orders whose status is reserved. This relationship applies both to a service that updates counters and to one that calculates totals from an order ledger.

We retain the evidence for each claim, record counterexamples and track revisions. These records let us compare two versions of the semantic model against the same cases. The research also asks which relationships a trained model can learn to recover on unfamiliar programs.

## Evidence to date

The early translators encoded program structure in a language-neutral intermediate representation. [RT-1](rt-1.md) preserved a redundant condition across languages. In a separate [Controlled Inventory assessment](ArchitectureRepository/research/Controlled-Inventory/A3/Independent-Assessment/Scientific-Assessment.md), the system identified aggregate relationships between orders and stock. A later consolidation step retained an incorrect equation. These results give us separate tests for discovery, retention and correction.

[Knowledge contract](ArchitectureRepository/architecture/Semantic-Knowledge-Contract.md) · [Proposed reconstruction experiment](round-trip.md) · [Specialist models](models.md)
