# Preservation contract for an independent design

Status is a bounded contract for the verified core and two profiles. It supports design and black-box evaluation against these obligations. It leaves full mission coverage and essentiality beyond the observed flows open.

| Obligation | Given | Observable acceptance |
| --- | --- | --- |
| Record and identify | Supply two distinguishable file states with labels in separate recording operations. | Both records remain separately identifiable in a fresh interaction. Their labels or equivalent caller-visible references can be correlated with the supplied states. |
| Compare selected records | Change a synthetic file between two successful recordings. Observe the distinct pair and compare the earlier record with itself. | The distinct pair exposes the changed content. The same-record observation omits that change. The observed working files and history remain unchanged in the tested comparison. |
| Apply a selected record | The live file is at the later of two recorded states. Request the earlier state under tested default conditions. | The live file contains the exact earlier bytes and both records remain identifiable. A later-target control that begins with later bytes preserves them. |
| KeepSafe profile | Configure a policy before recording multiple states. Vary one path under a matching policy and then under a nonmatching policy in a fresh control. | Under a match, historical comparison omits its change and application preserves its live bytes. Under a nonmatch, comparison exposes its change and earlier application restores its earlier bytes. |
| MVS profile | Add a new path after a successful recording. Repeat with the addition omitted. | A subsequent live inspection identifies the added path without another recording or changing measured files. The control omits that path. |

Treat the one-record MVS refusal and KeepSafe success from v2 as separate single observations. Repeating the refusal and distinguishing default admission from the environmental ability to write would be necessary to make a broader restoration guarantee. The prior Codex-assisted Windows diagnostic remains separately scoped evidence.

The observable references can be strings, other tokens, or API handles. The contract leaves interaction design, internal decomposition, algorithms, and storage open. None of those choices has been independently established as required. Any future implementation needs independent evaluation with fresh witnesses before equivalence can be claimed. Wider file policy semantics, integrity and maintenance, concurrent edits, and multi-file partial failure remain outside this contract.
