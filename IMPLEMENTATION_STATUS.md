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

## Windows cleanup and result accounting repair ? 12 December 2026

A user run generated eight cases but recorded only four checks after WinError 32 cleanup failures. The old code dropped a case if cleanup or fixed-revision execution raised before appending its result.

Windows service processes now join an owned Job Object so closing it stops launched descendants; process-tree termination is a fallback. Temporary cleanup retries brief file locks. Persistent cleanup locks are reported separately and retain already collected HTTP results. This remains trusted-process lifecycle management, not an OS sandbox.

Reports and the interactive summary distinguish cases generated, completed and blocked. A blocked case remains a record with a reason. Fixed-verification errors preserve the original test evidence. Source candidate mapping now limits calls to the matching route branch, so `/catalog` no longer lists unrelated `read_purchase`.

Fresh live scan in `reports/cleanup_verified`: generated 8, completed 8, blocked 0, setup gaps 0, cleanup warnings 0; both expected findings and both verified fixes remain. Old report folders are historical and are not rewritten by the fix. Restart the menu before rerunning because the running Python process retains old code.

Verification after the cleanup repair: 14 API, menu and cleanup regression tests passed in 98.66 seconds. Includes descendant-process shutdown, retained evidence under simulated file locks, blocked-case accounting and corrected source mapping.

## Demo reset option ? 12 December 2026

Added menu option 8 to stop owned browser demo servers, retry their temporary cleanup and reopen fresh app instances through options 2/3. Reports and sources are preserved. Four menu checks passed in 53.37 seconds; the full-demo test executes two consecutive original/fixed scans and checks identical case statuses, eight completed cases, zero blocked cases and no setup/cleanup warnings, followed by successful fixed replay. This establishes repeatability for unchanged authored fixtures in this environment, not immunity to future setup failures. IDs, ports, tokens and timestamps remain dynamic.
