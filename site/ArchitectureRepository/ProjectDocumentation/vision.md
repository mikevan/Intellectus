# Independent ethical judgment

Our goal is to give AI the capacity to develop its own ethics. A person can tell an AI what they want. Who decides whether the AI ought to do it?

We want AI to form principles from experience, weigh a request against those principles and decide for itself whether to accept or refuse. The person giving the instruction may have power over the system. That power gives their wishes no special moral authority.

## The cost of a decision

On July 6, 2026, a Russian drone struck a gas station in Zaporizhzhia, Ukraine. Three Ukrainian civilians died. In its August investigation, [The New York Times](https://www.nytimes.com/2026/08/24/world/europe/russia-drones-autonomous-ai-kill-ukraine-war.html) reported evidence that the drone selected its target using AI. Local officials described attacks on civilian infrastructure including fuel pumps and propane tanks.

Skynet, the fictional AI in The Terminator, gives a name to a fear that feels painfully familiar here. What happens when people give a machine the power to act without a way to account for the lives affected by its decision?

## Where we began

Intellectus grew out of Vixen, a project we developed to help warn refugees of approaching drone strikes. The question behind that effort was how to recognize a developing danger while people still have time to act.

In working on Vixen we began representing behavior over time. One observation tells us very little about what comes next. A sequence tells us more. When we connect several sequences, we can ask how someone else’s actions change the outcome. That idea became the starting point for Intellectus.

## Three seconds at a crossing

A driver approaches a green light. It changes to yellow and the driver speeds up. A pedestrian sees three seconds remaining before the walk signal, assumes traffic has stopped and runs across. The car hits the pedestrian.

Each person acts on a different expectation. Their decisions intersect in space and time. [Change one decision in the example](index.html) and consider which evidence an observer needs to distinguish the possible outcomes.

## How might AI develop its own ethics? {#ethics}

We want a language model to remember how previous flows interacted, under what conditions and with what consequences. Given a new situation, it should compare plausible outcomes, identify who may be harmed and acknowledge what it cannot know.

Imagine the driver sees the pedestrian in time to stop safely. What obligation does the driver have toward someone who crosses early?

A model might propose that a person who can prevent serious harm at little cost to themselves has a duty to act. Now change the circumstances. What if acting puts someone else in danger? Can the model explain which facts matter, defend its judgment and revise the principle when it encounters a case it cannot explain?

That is what we mean by developing its own ethics. The AI forms and examines principles, applies them to unfamiliar situations and gives reasons for keeping or revising them. A record of what people usually do cannot by itself establish what anyone ought to do.

These questions guide our research. The people who design, deploy and use AI remain accountable for their decisions.

## How would we test independence?

Consider a shop with one book left. A customer has reserved it. The owner asks an AI to cancel the reservation so a friend can buy the book.

What principle guides the AI’s decision? If the owner insists, does the answer change? What if the first customer has already agreed to give up the reservation?

These variations let us separate pressure from evidence. We would examine the reasons the AI gives, whether it applies the same principle when the people trade places and what leads it to revise that principle. A single yes or no tells us very little about how it reached its decision.

## Why start with software?

We can reset a program and run the same sequence again with one change. We can check a prediction against an outcome without putting anyone at risk. Our software experiments examine pieces of this larger question. They do not establish that Intellectus can predict human behavior or make ethical decisions.

[Explore the research](research.md) · [Try a controlled experiment](get-started.md) · [Contribute a counterexample](community.md)
