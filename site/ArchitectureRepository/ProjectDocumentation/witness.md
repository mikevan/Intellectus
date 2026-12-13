# Witness

Witness instruments program code and records which tests reach individual statements, branches and functions. DeepTest and UntangleIt consume this evidence.

## Observe an execution

The optional event record includes a run identifier, process, thread, sequence, timestamps and flow identifiers. A flow definition can appear many times in a trace. Use the instance identifier to distinguish individual executions.

A recorded path shows what ran. It leaves the purpose of the activity open to investigation.

## Source and examples

- [Temporal event definition](https://github.com/mikevan/Intellectus/blob/main/Witness/src/temporal.ts)
- [Witness source directory](https://github.com/mikevan/Intellectus/tree/main/Witness)
- [See how observations support claims](architecture.md)
- [Developer guide](developer-guide.md)
