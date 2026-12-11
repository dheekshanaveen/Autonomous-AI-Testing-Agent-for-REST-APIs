# Implementation status ? 11 December 2026

## Implemented

- Original runner and replay classification repairs.
- Disposable local copies, explicit pytest roots, original file content checks.
- `api-inspect`: framework imports, dependency manifests, tests, decorated route candidates and single-app FastAPI launch suggestions.
- `api-scan`: real application lifecycle, OpenAPI retrieval, shared-schema create/read discovery.
- Ownership policy workflows, response contract checks, and schema-invalid input mutations with valid controls.
- Bounded schema validator that reports unsupported constraints.
- Per-operation coverage inventory, redacted evidence, AST source candidates and frozen test replay.
- SQLite/browser demo with authored ownership and API response-type defects and corrected revision.
- Evaluation manifest and runner with independently declared fixture expectations.
- Detailed guide in `SYSTEM_GUIDE.md`.

## Latest verification

Latest broader verification: **32 passed, 1 deselected in 84.08 seconds**. The excluded test is the old benchmark showcase that rewrites its saved benchmark artifacts. API workflow, runner, verifier and the remaining existing tests all passed. Standalone frozen replay against the corrected fixture also passed with exit code 0.

Evaluation: 8 generated cases on each authored target. Faulty target: 2 expected findings, both fixes confirmed, no unexpected/missed declared fixture findings, no setup gaps, source unchanged. Fixed target: no findings, no setup gaps, source unchanged.

## Not completed / blocked

Independent third-party project evaluation was attempted but GitHub cloning failed. PyPI package installation was blocked by a socket permission error. Docker is installed but its daemon is unavailable. These are environment limitations; no successful independent evaluation or container isolation claim is made.

Automatic arbitrary-repository understanding, arbitrary business-rule inference, full JSON Schema/OpenAPI compliance, automatic dependency/service setup, general security scanning, reliable automatic code repair and OS sandbox execution remain unfinished.

See `reports/api_evaluation/evaluation.json` for measured fixture results and external evaluation status.

## Interactive presentation update

Added `start.cmd`, a numbered menu, browser app launch/cleanup, full-demo progress, escaped HTML evidence, arbitrary repository prompts and saved-plan replay. `DEMO_GUIDE.md` now starts with the menu presentation sequence. Seven menu/CLI checks passed in 45.00 seconds, including real HTTP full-demo/fixed replay and server shutdown; both the launcher and no-argument module entry were also smoke-checked. No browser window was opened during automated verification.
