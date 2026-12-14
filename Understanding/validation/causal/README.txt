WBS 3.1 public validation. Python 3.10+ standard library, offline.
Extract to a new folder. Run python verify.py and python test_causal.py -v.
Use python verify.py "notice suppressed" to inspect an individual case.
expected.json columns: release, dispatch, notice, remaining slots, pickup minute.
A string is an expected rejection. recorded/traces.json retains every intervention.
The decision packet and architecture.py come from WBS 1.4 v2.
Interventions replace node equations for one run. The example is synthetic.
