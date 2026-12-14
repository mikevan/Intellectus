WBS 3.2. Python 3.10 or later, standard library only.
Extract into an empty directory. Run python verify.py and python test_uncertainty.py -v.
Use python verify.py "unknown hold" to inspect the input and both complete calculations.
Each expected row lists evaluation count and sets of possible values for release, dispatch,
notice, remaining slots and pickup minute. Use recorded/traces.json for joint values.
Null expands a declared domain. Counts are not probabilities. The assumptions are synthetic.
The included model, packet, architecture and causal evaluator come from WBS 3.1 v1.
