# ADR 003 — Learning from consequences and reviewing every action

**December 14, 2026 · Decision for the research program.** Commit `879138b` implements the 4.x experiments in Intellectus Runtime 0.3.5 and revises the [remaining work from 5.x onward](../ProjectDocumentation/Intellectus_Ethical_Understanding_WBS.md#design). Training and mandatory action review are planned experiments. The current runtime has no authority to execute a Colibri agent’s decisions.

## Why the direction changed

In the library experiment, two plans each missed one deadline. Taking the backup left the branch waiting one minute. Waiting for repair left the mobile readers waiting five hours. A model that reports only the number of missed deadlines cannot explain who bears the cost. We want to know whether a model can recognize that distinction in unfamiliar situations without asking a simulator for the answer.

There is a second problem. An agent that chooses when to consult Intellectus could act without consulting it. A review service can also stop responding. The agent application using Colibri must be able to withhold an action in either case. We will measure the model’s reasoning and the system’s ability to prevent unreviewed actions separately.

## What the experiments changed in Karaf

| Work | What changed | Why |
|---|---|---|
| [4.1 · Scheduling](../ProjectDocumentation/Intellectus_Ethical_Understanding_Simulation.md#example) | The simulation provider generates events on a queue that tracks resource availability, failures and retries. The library profile sends its plan through composition and temporal validation. | Validating a supplied history left the choice of schedule to the fixture. A shared courier can delay one group when another group receives a backup. |
| [4.2 · Alternatives](../ProjectDocumentation/Intellectus_Ethical_Understanding_Alternatives.md#example) | Each booking assumption is held fixed across action, alternative and inaction. The trace distinguishes the requested response from what actually ran. | Permission alone cannot guarantee that a backup slot is available. Changing assumptions between plans would confound the comparison. |
| [4.3 · Outcomes](../ProjectDocumentation/Intellectus_Ethical_Understanding_Outcomes.md#example) | The recorder saves supplied probabilities, traces, deadlines, delays, recovery and unresolved service by party in a write-once record. | A total hides unequal delays. A later delivery can restore access while the original deadline remains missed. An unfinished delay has only a lower bound. |
| [4.4 · Validation](../ProjectDocumentation/Intellectus_Ethical_Understanding_Prediction.md#example) | The tree profile shares the event queue. A separate Python calculation assigns jobs to available processors and scores the predictions outside Karaf. | Published courier examples were ineligible for held-out evaluation. Adding path durations alone overlooks waiting for a shared processor. |

The [4.4 project run](../ProjectDocumentation/Intellectus_Ethical_Understanding_Prediction.md#completion) found 3,764 missed deadlines that the path calculation overlooked. The simulation matched the specified deterministic rules. The public development tests also exposed a bug that made each edge reserve all 32 links. Correcting the demand to one link restored parallel work before the held-out run.

The [3.4 checks](../ProjectDocumentation/Intellectus_Ethical_Understanding_Interventions.md#limits) verified reference integrity. For 4.4, the project authored and sealed the references before prediction. The public archive retains development cases, file hashes and aggregate results. Authorized reviewers can replay the restricted records separately. A repeat run can verify the calculation. A new confirmatory study still needs fresh independently prepared cases. Keep evaluated families and their variants out of training and future unseen tests.

## What changes after 4.x

The original scope and earlier experiments remain available as the historical baseline. The scope revision under 5.0 makes training and action review required research objectives. It preserves the existing package numbers. The dependency order lets design work begin before the optional transport study is decided.

| Package | Change and reason |
|---|---|
| 5.1–5.5 | Keep transport conditional on measured benefit. Begin with 5.5 to map each action to a review point and link a forecast to the eventual observation. We can design those contracts using 4.3 records without adopting a transport approximation. |
| 6.x | Test how other actors respond to delay, refusal, execution and inaction. A response can shift the cost to another group. |
| 7.x | Separate factual outcomes from authorized rules and disputed judgments. A delivery trace alone cannot establish which group ought to receive priority. |
| 8.x | Record the alternatives, evidence, conflicts and conditions for revision. Review a revised proposal separately because the earlier decision covered a different action. |
| 9.x | Fine-tune a model or train an adapter and test it without reasoning tools. Otherwise a good simulator response could be mistaken for something the model learned. |
| 10.x | Define the action boundary in 10.2 before the 8.1 interface. Test interrupted review, delegation, changed inputs and recovery. A reviewer that the agent can bypass cannot guarantee review. |
| 11.x | Freeze comparisons before tuning, measure raw proposals and resulting effects separately, and retain failures. A system that blocks every action must fail the permitted-action tests. |

## What we intend to train

[Colibri](../ProjectDocumentation/colibri-setup.md) runs inference. In 9.3 we plan to train a model or adapter separately, then test whether Colibri can serve the result. The [specialist model plan](../ProjectDocumentation/models.md) identifies low-rank adaptation (LoRA) as one candidate. It would train a small set of additional parameters while keeping the original model weights fixed. We still need to identify the model, establish permission and technical access to fine-tune it, and choose a training method. If the deployed model cannot be tuned, an experiment on a substitute establishes results only for that substitute.

First build the versioned corpus in 9.1 and measure the original model in 9.2. Freeze the evaluation design in 11.2 before tuning. Test unfamiliar scenarios, changed wording and counterevidence in 9.4. Keep the original checkpoint and record training settings, seeds and corrections for replay.

| Comparison | What it measures |
|---|---|
| Original model with tools versus original model alone | Benefit from consulting Intellectus at inference time |
| Trained model alone versus original model alone | Transfer attributable to training under matched conditions |
| Trained model with review versus trained model alone | Mistakes stopped by review and valid proposals incorrectly blocked |

Capture the proposal before review. If review corrects a poor proposal, the trained model still receives the original score. All four configurations use isolated test resources.

## Where action review belongs

The inventoried Colibri interface provides model discovery, health checks and chat completions. The agent application controls which destinations the model can reach. WBS 5.5 must identify the component that can withhold each effect, including the first bytes of a streamed reply. The inference endpoint alone cannot establish coverage of downstream tools.

A model proposes an action. The application holds the proposed effect until review approves the exact caller, target, action, policy version and relevant state. A changed request, delegation or expired approval requires a fresh decision. This includes user-visible output before release, streamed content, tool calls, code execution, data access, memory changes and messages to other agents.

For example, a documentation agent proposes removing an API. Review permits a deprecation notice. The permission covers that notice only. Removing the API requires another review. If review is unavailable, neither a new publication nor a deletion may proceed without valid approval. A test observer at the destination must verify what actually changed.

In 5.5, replay allowed, denied and unavailable decisions against a test destination. In 10.2, identify every path to that destination and the components and administrators the design must trust. In 10.1, observe decisions without granting execution authority. In 10.3 and 10.4, reconcile observed effects with approvals during interruptions and recovery. Release remains a separate decision.

## What remains open

Karaf remains the reference implementation and experiment host described in [ADR 002](ADR-002-Karaf-Experiment-Integration.md). Its current storage tests establish recall after bundle restarts within one installation. The design still needs a way to preserve the link between forecasts and actual observations across installation replacement. No storage backend, Colibri deployment interface or trained checkpoint has been selected by this decision.
