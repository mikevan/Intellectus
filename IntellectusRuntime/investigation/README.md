# Structural package inspection

Run from the Intellectus monorepo with Node and a Python 3.11 or later executable.

```powershell
node IntellectusRuntime/investigation/inspect-python.mjs <package-directory> <python-executable> <new-output-file>
```

This adapter reads Python project scripts from pyproject.toml, scans the src layout without importing the target, measures functions with the existing complexity build, and gives source positions for structural candidates and literal parser registrations. It uses the parser dependency installed by Understanding and the Python grammar shipped by complexity. A source parse failure is recorded explicitly. An existing output path is rejected. The JSON labels unimplemented investigation stages as unresolved.
