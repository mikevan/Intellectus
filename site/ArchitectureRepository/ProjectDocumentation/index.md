# Intellectus

[Current Research Goals](#current-research-goals) | [Experimental testing evidence](testing-evidence.md) — direct access to protocols, recorded checks, raw outputs and independent assessments.

# What if computers could understand what they do?

Imagine buying a birdhouse. One person builds it with a hammer and nails. Another uses screws and a drill. A third uses glue. The methods are different, but you recognize what they have in common: a place for birds to live.

Can a computer discover that common purpose without being told what to look for?

Intellectus is an open-source research project investigating that question. We start with software because we can observe what it does and test whether our conclusions are right.

[See how we investigate](research.md) | [Explore the vision](vision.md) | [Source code](https://github.com/mikevan/Intellectus)

## Why Intellectus?

Modern artificial intelligence systems can examine software, describe its behavior, and explain how individual functions and application flows interact. Intellectus does not seek to recreate that capability.

Instead, Intellectus investigates whether an understanding of software can be acquired, explicitly represented, preserved, independently verified, and applied independently of the artificial intelligence system and implementation from which it was derived.

The research explores a temporal, flow-based ontology that represents what an application accomplishes, how its state changes over time, and how individual flows compose into a broader functional purpose.

Our central research hypothesis is that this representation can contain sufficient semantic knowledge for an independent intelligence to understand individual flows, explain their relationships, predict application behavior, and produce a coherent narrative of its functional purpose without access to the original implementation.

We evaluate understanding through independently observable evidence rather than the plausibility of an explanation or the confidence of the intelligence producing it. To test that hypothesis, we will compare ontology-based understanding with conventional AI analysis of source code and ordinary semantic summaries, using the same behavioral questions and previously unseen scenarios.

Intellectus does not presume that its approach offers an advantage over existing artificial intelligence systems. Establishing whether such an advantage exists is itself a research objective.

## Following instructions is not the same as understanding

A recipe tells you how to make a cake. You can translate that recipe into another language without ever baking a cake.

If you understand baking, you know how ingredients and methods work together. You can use that knowledge to create a new kind of cake, not just follow an existing recipe.

We want to find out whether computers can develop a comparable kind of understanding, then demonstrate it through evidence.

## How we approach the problem

Imagine a group of people trying to figure out how an unfamiliar machine works. One looks at the parts. Another watches it run. Another changes something to see what happens. Someone else looks for a mistake in their explanation.

We use the same principle with computer programs: different methods investigate the same problem, contribute evidence and challenge each other's conclusions.

[Meet the seven specialists](architecture.md)

## What have we learned so far?

| What we tried | What we learned |
|---|---|
| Convert software between languages | Copying the instructions does not necessarily capture their meaning. |
| Compare programs with the same observable behavior | Different implementations can produce the same verified results in a limited test. |
| Ask AI to explain and revise a rule | AI sometimes corrects its explanation, but has not consistently added knowledge beyond conventional calculation. |
| Examine real applications with cooperating parts | Our first compositional experiment verified relationships in both applications using deterministic methods. AI did not add a verified new relationship. |

[See the measurements and evidence](analytics.md) | [Read the research record](research.md)

## Where could this lead?

If computers can understand how the parts of a system work together, they may eventually help us understand how entire systems work, how they change over time, and what could happen if we change something.

That is the long-term vision. We have not achieved it yet.

[Discover the research vision](vision.md) | [Read the scientific foundations](foundations.md)

## Join the investigation

Intellectus is open research. We publish the successes, the failures and the evidence behind both. You do not need a degree to ask a good question.

Michael Van Geertruy originated and directs the research.

[Explore the software](projects.md) | [Community](community.md) | [Research archive](archive.html)

## Current Research Goals {#current-research-goals}

December 2026 — Mathematical foundations for understanding

Intellectus is investigating how recent mathematical breakthroughs can inform the understanding of interacting behaviors. The immediate goal is to build applications that use Intellectus as an understanding platform, without modifying the platform itself. Three independent research spikes will test whether application-specific mathematics adds measurable value to acquired semantic knowledge.

### Spike 1 — Behavioral fluid dynamics

The [Navier–Stokes existence and smoothness problem](https://www.claymath.org/millennium/navier-stokes-equation/) examines how fluid motion evolves. In September 2026, OpenAI [announced a proof](https://openai.com/index/navier-stokes-solution/) of finite-time singularity formation in three-dimensional fluid dynamics.

We are investigating whether the principles of interacting flows, conservation, feedback and instability can help Intellectus understand the collective behavior of a system. The initial application models a manufacturing facility with receiving, assembly and shipping activities that interact through finite resources. We will compare the existing temporal ontology with a discrete dynamical representation, using independently verified behavior. We are not assuming that behavioral flows obey the physical equations of fluids.

Status: application integration passed. Witness captured 36 flow instances with behavioral parity, and the existing native temporal engine passed 179 scoped verification checks. Semantic acquisition and comparative qualification remain pending.

### Spike 2 — Cooperative game theory

The [Unique Games Theorem](https://github.com/openai/math/tree/main/preprints/The-Unique-Games-Theorem-September-23-2026), announced in 2026, addresses the computational difficulty of approximating certain constraint satisfaction problems. It provides a motivation for examining the limits of knowledge reconciliation, not a new general-purpose optimization algorithm.

We will use cooperative game theory and constraint optimization to investigate whether the seven specialists can contribute more independently verifiable knowledge by rewarding genuine discovery, justified correction and constructive disagreement. We will compare existing collaboration with independent acquisition and a contribution-based reconciliation rule. Verified evidence must take precedence over agreement or reward.

Status: exploratory protocol prepared; experiments pending.

### Spike 3 — Strategic behavioral understanding

Classical noncooperative game theory studies the interaction of independent participants with distinct objectives. It is mathematically distinct from the Unique Games Conjecture, but complements our research into competing constraints.

We will investigate whether Intellectus can distinguish an actor's observable behavior from the objective that might explain it. A controlled simulation of producers, distributors and consumers will allow us to test objective hypotheses against known reference conditions, including cases in which the available evidence cannot distinguish competing explanations.

Status: exploratory protocol prepared; experiments pending.

### Why this matters

Understanding an individual behavior is not the same as understanding a system of interacting behaviors. These spikes test whether Intellectus can support applications that reason about collective dynamics, collaboration and competing objectives using acquired semantic knowledge. They are application-level investigations, not claims of general understanding or architectural changes.

The recently announced mathematical proofs remain subject to independent scrutiny and broader mathematical acceptance. The proposed applications use established methods where appropriate and will be assessed on their own evidence.

[Logical-flow ontology review and proposed extensions](ArchitectureRepository/research/Weekend-Spikes/Logical-Flow-Ontology-Review.md) | [Experiment register](ArchitectureRepository/research/Weekend-Spikes/Experiment-Register.md) | [Weekend research protocols](ArchitectureRepository/research/Weekend-Spikes/README.md) | [Mathematical reasoning research proposal](ArchitectureRepository/research/Mathematical-Reasoning-Extensions.md) | [Clay Mathematics Institute's December 2026 update](https://www.claymath.org/news/millennium-prize-problems-update/)
