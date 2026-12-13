# Replay two inventory orders

An order reserves the last three units of a product. A second customer tries to reserve one. What happens if the first customer cancels?

In Controlled Inventory, you can replay these decisions and check the result. This exercise tests the reference application. The recorded baseline uses Python 3.14. Start with that version and a [source checkout](https://github.com/mikevan/Intellectus). No model download is needed.

## Follow two orders

From the checkout root, start the program.

~~~
python -B site/ArchitectureRepository/research/Controlled-Inventory/Reference/app.py
~~~

Enter one line at a time.

~~~
{"op":"register","product":"book","quantity":3}
{"op":"reserve","product":"book","order":"A","quantity":3}
{"op":"reserve","product":"book","order":"B","quantity":1}
{"op":"cancel","order":"A"}
{"op":"reserve","product":"book","order":"B","quantity":1}
{"op":"inspect"}
~~~

The first attempt at B returns insufficient_inventory. Cancelling A releases three units. The retry succeeds because the failed attempt left no order behind. Inspection shows two available units, one reserved unit and zero fulfilled units. Stop the process with Ctrl+C.

## Change the order of events

Start a fresh process with the same command. Register the books and reserve all three for A. This time cancel A before B makes its first request. B succeeds immediately. Compare the two order histories even though the final balances match.

[How the model represents the interaction](semantic-model.md)

## Check the full reference behavior

~~~
python -B site/ArchitectureRepository/research/Controlled-Inventory/Control/qualify.py
~~~

The verifier runs 15 scenarios in fresh processes. Compare the summary with the [recorded baseline](ArchitectureRepository/research/Controlled-Inventory/Control/Qualification.json). Expect 1,518 checks, 1,518 passes and an empty failures list. This result covers the reference program only.

## Continue

- [Compare implementations](equivalence.md) to see how a single input can disprove a prediction.
- [Explore reconstruction](round-trip.md) to see why checking the final balance alone misses errors.
- [Reproduce RT-1](rt-1.md) to investigate cross-language translation.
- [Set up the full environment](experiment-setup.md) for runtime and model experiments.
- [Read the installation guide](portability.md) for platform-specific instructions.
