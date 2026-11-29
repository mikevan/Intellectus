# Application flows as the unit of semantic investigation

CU-1 qualified bounded cross-activity predictions. CU-2 showed that retaining a state and reaching it under default conditions can diverge. CU-3 showed that passing an application guard leaves execution obligations unresolved. The communication experiment showed that correct endpoint predictions can hide an incorrect account of how the outcome arises. Together these findings motivate investigating complete application flows before defining a semantic model.

A meaningful flow begins at an observable entry and ends at a distinguishable outcome under stated conditions. Multiple implementation paths can establish the same outcome. One entry can also lead to several meaningful outcomes, including refusals and incomplete operations. MBCC control constructs, source structure, and runtime traces provide evidence for distinguishing those cases. Method boundaries and control-flow nodes carry provenance. The semantic model organizes acquired knowledge around effects, obligations, and relationships between whole flows.

Build the observed functional mission from the verified flow portfolio. Preserve each supported obligation, the conditions under which it holds, its counterexamples and its evidence. Distinguish this mission from independently declared author intent. An alternative implementation may meet the obligations with a different decomposition, algorithm, or execution path. Design starts after the mission and preservation obligations have been established.

- [Next experiment](Protocol.md)
- [Static CLI inventory](Cli-Inventory.json)
- [CU-1 through CU-3 evidence](../Compositional-Understanding/README.md)
- [Communication findings](../Inter-Specialist-Communication/Findings.md)

## Execution boundary correction

The [autonomous investigation record](Autonomous-01/Findings.md) defines the package-only acceptance criterion and classifies the earlier application-mission runs as Codex-assisted.

[Autonomous-02](Autonomous-02/Findings.md) adds an independently qualified two-record comparison and provisional observed missions for both subjects.

[Autonomous-03](Autonomous-03/Findings.md) extends the provisional mission with independently qualified selected-state application and preserves both mission versions.

[Autonomous-04](Autonomous-04/Findings.md) qualifies two distinct capability profiles and records an implementation-independent [preservation contract](Autonomous-04/Preservation-Contract.md).

[Semantic reconstruction and synthesis](Semantic-Expression/Findings.md) evaluates two independently generated implementations against the frozen Mission v3 contract.
